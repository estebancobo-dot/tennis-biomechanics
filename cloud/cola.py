"""Paso 8 (14-11, #281-#283): the cloud's job queue, run by GitHub Actions every 30 minutes without any chat session.

`config/cola_nube.yaml` (main branch) lists the jobs. The branch `nube-logs` keeps their state (`cola/estado.json`),
the spend (`cola/gasto.json`) and a readable summary (`cola/estado.md`). Each pass:
  1. looks at the jobs that are running and records the finished ones (their estado.json on the Modal volume);
  2. launches the pending jobs whose turn has come on the first free source with room for them: Kaggle (its weekly GPU
     hours) → Modal (its monthly credit, never past CAP_USD) → the PC (when it is on). A job with no room waits for the
     next pass with the reason written; it never stops the queue.
A whole match only runs with `aprobado: true` (#262: the user approves every full analysis). Nothing here deletes
anything. The pure part (what to do) is tested without Modal (tests/test_cola.py); `main` does it.

    python cloud/cola.py --cola config/cola_nube.yaml --logs <nube-logs checkout> [--en-seco]
"""
from __future__ import annotations

import argparse
import calendar
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))     # the core's request contract (P0.5d)

APP = "tennisbio"
VOLUME = "tennisbio-datos"
# Modal: 30 $ of credit a month and the account's limit at 30 $ (the hard stop); the queue stops launching before it
CREDIT_USD = 30.0
CAP_USD = 29.5
# cost estimates (14-11, measured: Osaka 3.8 $ for ~70 min of video, Pegula 7.3 $ / 112 min, Zheng 6.9 $ / 117 min;
# a 10-minute test 0.40-0.60 $; the report 0.03-0.08 $), with margin; the real Usage page was 4 % above our sums
USD_PER_VIDEO_MIN = 0.065
USD = {"prueba": 0.8, "informe": 0.15, "medir": 0.5}
# 06-12 (M6): the whole F3Set validation on Modal (scripts/validate_recall.py --spotter, cloud/modal_app.py f3set): 4 h
# on Kaggle's 2 T4 (medir_f3set_hoy_d, 22-11); upper estimate on one L4
USD_F3SET = 4.0
# 06-12 (task #44): the analysed matches' measures again from their saved windows (cloud/modal_app.py medidas); the probe
# (sondear) is minutes of one container, the recompute the fine passes of the six matches from their caches
USD_MEDIDAS = {"sondear": 0.3, "recalcular": 3.0}
DEFAULT_VIDEO_MIN = 210                     # the longest of the six, when a job does not say its length
ACTIONS = ("prueba", "partido", "informe", "medir", "comparar", "leer", "investigar", "inventario")
# 15-11 (#304): «investigar» runs scripts/youtube_research.py on a Kaggle CPU session (YouTube lets Kaggle download;
# it refuses this cloud): no GPU hours, none of the 2 GPU sessions; its texts and frames come to nube-logs
# (cola/investigacion/<id>/), as the PC's come to pc-logs
RESEARCH_EXT = (".json", ".txt", ".jpg")
# 15-11 (T24): a test or a match may run in parts, each a job of its own: `etapas` (the stages it runs), `cpu: true` (a
# Kaggle CPU session: no GPU hours, none of the 2 GPU sessions) and, for a test, `junto_a` (the job whose output folder
# it carries on). Measured on the final and Gauff (14-11): ~39 % of a GPU session went to stages with the GPU idle
# (scenes, court, audio at the start; views and the clips at the end)
STAGE_NAME = re.compile(r"[a-z_]+")


def cpu_job(job: dict) -> bool:
    """A job for a Kaggle CPU session (#304, T24): no GPU hours, none of the GPU sessions."""
    return job.get("accion") in ("investigar", "informe") or job.get("cpu") is True
# 15-11 (R52): «leer» copies small text files of the volume to nube-logs, for a diagnosis without GPU or Modal credit
READ_EXT = (".json", ".txt", ".md", ".log")
READ_MAX_BYTES = 512 * 1024
KAGGLE_SESSIONS = 2            # T20 (14-11): Kaggle runs 2 batch GPU sessions at once; one notebook per job
# Kaggle (paso 8b): ~30 GPU hours a week (the figure floats; the account shows it); the queue keeps 2 h of margin. One
# notebook, so one Kaggle job at a time. Hours per job until measured: a test 1 h, a match 3 × its video.
KAGGLE_CAP_H = 28.0
KAGGLE_H = {"prueba": 1.0, "medir": 0.5}
# 14-11 22:20: measured (prueba v19, Kaggle with both T4s: 2899 s for 10 min of video = 0.081 h per minute; it was
# 0.05, a guess that would have let two matches start into a week without their hours)
# 15-11 00:15: with the racket on the GPU (R48, prueba v20: 1372 s for 10 min = 0.038 h per minute), with margin
KAGGLE_H_PER_VIDEO_MIN = 0.045
# 14-11: a session that ends without its job done is launched again, up to KAGGLE_TRIES times; then the job is an error
# with the reason. Queued in Kaggle (its free GPUs busy) it waits: relaunching every 10 minutes (13:48-14:32) sent it to
# the back of Kaggle's queue each time and gave the job up after 4 tries; only after 45 minutes queued is it relaunched.
# 14-11 20:55 (R46): the probe was refused with «Maximum batch GPU session count of 2 reached» while both our jobs
# were «queued»: Kaggle had accepted them (they hold our 2 sessions) and was waiting for free T4s. Relaunching after
# 45 minutes only put them at the back again: now 3 h (a session never started by then is taken as lost)
KAGGLE_QUEUE_MAX_S = 3 * 3600
KAGGLE_TRIES = 4
SOURCES = ("kaggle", "modal", "pc")
FINAL = ("hecho", "error")
# 14-11 (R40: Gauff's test ran «well» with 0 scoreboard readings): a test with a C0 or C1 fault is not passed: «revisar»,
# and the match after it does not start until it is looked at
SERIOUS = ("C0", "C1")


def month(now: float) -> str:
    return time.strftime("%Y-%m", time.gmtime(now))


def estimate_usd(job: dict) -> float:
    """What a job may cost on Modal (an upper estimate)."""
    if job["accion"] == "partido":
        return round(USD_PER_VIDEO_MIN * float(job.get("minutos_video") or DEFAULT_VIDEO_MIN), 2)
    if job["accion"] == "medir" and job.get("prueba") == "f3set":
        return USD_F3SET
    if job["accion"] == "medir" and job.get("prueba") == "medidas":
        return USD_MEDIDAS["sondear" if job.get("sondear", True) else "recalcular"]
    return USD[job["accion"]]


def week(now: float) -> str:
    return time.strftime("%G-W%V", time.gmtime(now))


def estimate_h(job: dict) -> float:
    """Kaggle GPU hours a job may take (an upper estimate until measured); a CPU session takes none (#304)."""
    if cpu_job(job):
        return 0.0
    if job.get("horas"):                         # 21-11: a job that says its own (F3Set: ~4.5 h on a T4)
        return float(job["horas"])
    if job["accion"] == "partido":
        return round(KAGGLE_H_PER_VIDEO_MIN * float(job.get("minutos_video") or DEFAULT_VIDEO_MIN), 2)
    return KAGGLE_H.get(job["accion"], 1.0)


def kaggle_room(spend: dict, now: float, state: dict | None = None) -> float:
    """Kaggle GPU hours left this week. 15-11 (R49): from Kaggle's own counter when this pass read it (spend
    «kaggle_real»: its used hours, by its own week, which starts on Saturday) minus what the running jobs may still
    take (their estimate less the time they have run); else our own ledger (real hours of the finished jobs,
    estimates of the running ones). The ledger alone had kept estimates of jobs that never ran and said 1.4 h left
    when Kaggle had ~24."""
    real = spend.get("kaggle_real") or {}
    if real.get("usadas_h") is not None and state is not None and now - float(real.get("ts", 0)) < 3600:
        est = {}
        for w in spend.get("kaggle", {}).values():
            for jid, r in (w.get("trabajos") or {}).items():
                est[jid] = float(r.get("estimado_h", 0.0))
        left = 0.0
        for jid, st in state.items():
            if isinstance(st, dict) and st.get("estado") == "en_marcha" and st.get("donde") == "kaggle" \
                    and not cpu_job(st):                                   # a CPU session: no GPU hours
                ran = (now - float(st.get("lanzado_ts", now))) / 3600 if st.get("arranco") else 0.0
                left += max(0.0, est.get(jid, 1.0) - ran)
        cap = min(KAGGLE_CAP_H, float(real.get("total_h") or 30.0) - 2.0)
        return round(cap - float(real["usadas_h"]) - left, 2)
    w = spend.get("kaggle", {}).get(week(now), {})
    used = sum(float(r.get("horas", r.get("estimado_h", 0.0))) for r in w.get("trabajos", {}).values())
    return round(KAGGLE_CAP_H - used, 2)


def refresh_estimates(state: dict, spend: dict, jobs: dict) -> None:
    """R49 (15-11): a running Kaggle job's reservation follows the current measured rate (the final kept 17.9 h,
    estimated before R48 made a match ~2 times cheaper, and held the week's room)."""
    for w in spend.get("kaggle", {}).values():
        for jid, r in (w.get("trabajos") or {}).items():
            st = state.get(jid) or {}
            if st.get("estado") == "en_marcha" and jid in jobs:
                r["estimado_h"] = estimate_h(jobs[jid])


def kaggle_quota() -> dict | None:
    """Kaggle's own GPU quota counter (used, allowed, renewal), or None when it cannot be read."""
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi

        api = KaggleApi()
        api.authenticate()
        g = api.quota_view()
        q = g.gpu_quota
        return {"usadas_h": round(q.time_used.total_seconds() / 3600, 2),
                "total_h": round(q.total_time_allowed.total_seconds() / 3600, 2), "renueva": str(g.quota_refresh_time)}
    except Exception as e:  # noqa: BLE001 — the ledger is used instead, and said
        print(f"cola: cuota real de Kaggle no leída ({type(e).__name__}: {str(e)[:120]})")
        return None


def fresh(result: dict | None, st: dict) -> bool:
    """The estado.json read belongs to this launch (14-11: a match brought up to date has an old «hecho» from its first
    analysis in the same folder; read before the new session writes its own, the job would look finished)."""
    if not result:
        return False
    try:
        started = calendar.timegm(time.strptime(str(result.get("inicio")), "%Y-%m-%d %H:%M:%S"))
    except (TypeError, ValueError):
        return True
    return started >= float(st.get("lanzado_ts", 0.0)) - 300


# 21-11: a notebook left «queued» for hours while a job launched after it started at once (medir_raqueta_p100, 13:11):
# Kaggle had free GPUs and that notebook was stuck (R45); it is launched again in a new one without waiting 3 h
STUCK_QUEUE_S = 45 * 60
# 22-11 (actualizar_zheng_b): a «running» session whose machine has done nothing this long (its runner's sampler:
# «inactiva_desde», CPU < 5 % and every GPU < 2 %) is stuck: its analysis had ended at 19:32 and the session went
# on until it was deleted at 20:42, using GPU quota. Deleted and launched again once; a second time, an error
KAGGLE_IDLE_MAX_S = 45 * 60
IDLE_TAG = "sesión parada"


def kaggle_step(st: dict, kstatus: str, result: dict | None, now: float, newer_started: bool = False) -> tuple[str, str]:
    """What to do with a running Kaggle job: («recoger» | «relanzar» | «error» | «nada», reason). Its estado.json on
    Modal decides when it is final; else Kaggle's own status: queued too long, ended with an error, or ended (12 h at
    most) without the job done → launched again (it goes on from what it saved), up to KAGGLE_TRIES."""
    if result and result.get("estado") in FINAL:
        return "recoger", ""
    if kstatus == "queued" and now - float(st.get("lanzado_ts", now)) > KAGGLE_QUEUE_MAX_S:
        why = f"en cola de Kaggle más de {KAGGLE_QUEUE_MAX_S // 60} min sin arrancar"
    elif kstatus == "queued" and newer_started and now - float(st.get("lanzado_ts", now)) > STUCK_QUEUE_S:
        why = (f"en cola de Kaggle más de {STUCK_QUEUE_S // 60} min mientras otro trabajo lanzado después ya arrancó "
               "(cuaderno atascado)")
    elif kstatus == "desconocido" and now - float(st.get("lanzado_ts", now)) > 600:
        # 14-11: a launch Kaggle refused (or a notebook it does not know) left the job «running» with nothing behind it
        why = "Kaggle no tiene ninguna sesión de este trabajo"
    elif kstatus in ("error", "cancelacknowledged"):
        why = f"la sesión de Kaggle acabó con «{kstatus}» sin escribir su estado"
    elif kstatus == "complete":
        why = "la sesión de Kaggle acabó sin terminar el trabajo (dura 12 h como mucho): sigue desde lo guardado"
    elif kstatus == "running" and result and result.get("inactiva_desde") \
            and now - float(result["inactiva_desde"]) > KAGGLE_IDLE_MAX_S:
        why = (f"{IDLE_TAG}: {(now - float(result['inactiva_desde'])) / 60:.0f} min con la máquina sin hacer nada "
               "(CPU < 5 %, GPU < 2 %) y sin acabar: se borra su cuaderno y sigue desde lo guardado")
        if st.get("parada"):
            return "error", f"{why} (otra vez tras relanzarla: se mira antes de gastar más cuota)"
    else:
        return "nada", ""
    tries = int(st.get("intentos", 1))
    return ("relanzar", why) if tries < KAGGLE_TRIES else ("error", f"{why} ({tries} intentos)")


def run_path(job: dict, source: str = "modal") -> str:
    """Where the job's estado.json goes on the volume (cloud/modal_app.py; a Kaggle test keeps its own folder, so it
    never writes over a test made by Modal: cloud/kaggle/correr.py with --salida-remota)."""
    a = job["accion"]
    if a == "medir" and job.get("prueba") in ("f3set", "medidas") and source == "modal":   # 06-12: its own folder, by its id
        return f"/runs/{job['id']}/estado.json"
    if (source == "kaggle" and (a == "prueba" or job.get("etapas"))) or a in ("medir", "investigar"):
        return f"/runs/kaggle_{job['id']}/estado.json"
    if a == "partido":
        return f"/runs/partido_{job['partido']}/estado.json"
    if a == "prueba":
        return f"/runs/partido__prueba_{job['partido']}/estado.json"
    return f"/runs/{job.get('tag') or job['id']}/estado.json"


TEST_PREFIX = "_prueba_"           # cloud/nube.py TEST_PREFIX (tests/test_cola.py keeps them equal)


def output_root(job: dict, source: str) -> str:
    """The volume folder that holds the job's match folder. 14-11 (T9): every Kaggle test its own
    (/kaggle_pruebas/<id>/output), so a test with new code never writes over the one it is compared with; before,
    all of them shared /kaggle_pruebas/output."""
    if job["accion"] == "prueba" and source == "kaggle":
        return f"/kaggle_pruebas/{job.get('junto_a') or job['id']}/output"     # T24: a part goes on in the first's
    return "/output"


def output_of(job: dict, source: str) -> str:
    """The job's match folder on the volume (its manifest.json and strokes files)."""
    mid = (TEST_PREFIX if job["accion"] == "prueba" else "") + str(job.get("partido", ""))
    return f"{output_root(job, source)}/{mid}"


def check_queue(jobs: list[dict]) -> list[str]:
    """What is wrong in the queue file (a wrong job is never launched; the others go on)."""
    bad, ids = [], set()
    for j in jobs:
        jid = j.get("id")
        if not jid or not re.fullmatch(r"[A-Za-z0-9_.-]+", str(jid)):
            bad.append(f"trabajo sin id válido: {j}")
            continue
        if jid in ids:
            bad.append(f"{jid}: id repetido")
        ids.add(jid)
        if j.get("accion") not in ACTIONS:
            bad.append(f"{jid}: acción {j.get('accion')!r} (vale {', '.join(ACTIONS)})")
        if j.get("accion") in ("prueba", "partido") and not j.get("partido"):
            bad.append(f"{jid}: falta el partido")
        if j.get("accion") == "medir" and not j.get("prueba"):
            bad.append(f"{jid}: falta la prueba de concepto («prueba»)")
        if "config" in j and (not isinstance(j["config"], dict) or j.get("accion") != "prueba"):
            bad.append(f"{jid}: «config» es un diccionario de ajustes y solo vale para una prueba")
        if j.get("accion") == "comparar" and not (j.get("a") and j.get("b")):
            bad.append(f"{jid}: comparar necesita «a» y «b» (dos trabajos de la cola o dos carpetas del volumen)")
        if j.get("accion") == "leer":
            rutas = j.get("rutas")
            if (not isinstance(rutas, list) or not rutas or not all(
                    isinstance(r, str) and r.startswith("/") and ".." not in r and r.endswith(READ_EXT) for r in rutas)):
                bad.append(f"{jid}: leer necesita «rutas»: ficheros del volumen ({', '.join(READ_EXT)}), rutas absolutas")
            if j.get("filtro") is not None:
                try:
                    re.compile(str(j["filtro"]))
                except re.error as e:
                    bad.append(f"{jid}: «filtro» no es una expresión regular ({e})")
        if j.get("accion") == "investigar" and (not str(j.get("urls") or "").strip()
                                                or j.get("donde", "cualquiera") not in ("cualquiera", "kaggle")):
            bad.append(f"{jid}: investigar necesita «urls» (los vídeos) y va en Kaggle")
        if j.get("donde", "cualquiera") not in ("cualquiera", *SOURCES):
            bad.append(f"{jid}: donde {j.get('donde')!r}")
        if "etapas" in j and (j.get("accion") not in ("prueba", "partido") or not isinstance(j["etapas"], list)
                              or not j["etapas"] or not all(isinstance(e, str) and STAGE_NAME.fullmatch(e)
                                                            for e in j["etapas"])):
            bad.append(f"{jid}: «etapas» es una lista de etapas y solo vale para una prueba o un partido")
        if j.get("cpu") is True and not (j.get("accion") == "medir" or
                                         (j.get("accion") in ("prueba", "partido") and j.get("etapas"))):
            bad.append(f"{jid}: «cpu» solo vale para medir o para una parte (con «etapas») de una prueba o un partido")
        if j.get("junto_a") and (j.get("accion") != "prueba" or not j.get("etapas") or not j.get("tras")):
            bad.append(f"{jid}: «junto_a» solo vale para una parte (con «etapas» y «tras») de una prueba")
    by = {j.get("id"): j for j in jobs}
    for j in jobs:
        o = by.get(j.get("junto_a")) if j.get("junto_a") else None
        if j.get("junto_a") and (o is None or o.get("partido") != j.get("partido") or o.get("junto_a")):
            bad.append(f"{j.get('id')}: «junto_a» {j['junto_a']} no es la primera parte de la misma prueba")
    for j in jobs:
        if j.get("tras") and j["tras"] not in ids:
            bad.append(f"{j.get('id')}: «tras» {j['tras']} no está en la cola")
        more = j.get("espera_tambien")
        if more is not None and (not isinstance(more, list) or any(m not in ids for m in more)):
            bad.append(f"{j.get('id')}: «espera_tambien» es una lista de trabajos de la cola")
    return bad


def modal_room(spend: dict, now: float) -> float:
    """Dollars Modal can still take this month: the cap minus what the month already used (the Usage page figure the
    user gave, `base_usd`, plus every job the queue launched since, at its real cost when known, else its estimate)."""
    m = spend.get("modal", {}).get(month(now), {})
    used = float(m.get("base_usd", 0.0)) + sum(float(r.get("coste_usd", r.get("estimado_usd", 0.0)))
                                               for r in m.get("trabajos", {}).values())
    return round(CAP_USD - used, 2)


def set_base(spend: dict, base: dict):
    """What each month used in Modal before this queue's jobs (the Usage page figure, config/cola_nube.yaml)."""
    for m, usd in base.items():
        spend.setdefault("modal", {}).setdefault(str(m), {"trabajos": {}})["base_usd"] = float(usd)


def note_start(st: dict, kstatus: str, now: float) -> None:
    """R46 (14-11, the user: «¿cuándo hay máquinas?»): when Kaggle first runs the session, and how long it waited in
    Kaggle's queue, to learn its free hours from data (cola/estado.json: «arranco», «espera_min»)."""
    if kstatus == "running" and not st.get("arranco"):
        st["arranco"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime(now))
        st["espera_min"] = round((now - float(st.get("lanzado_ts", now))) / 60)


def cancel(state: dict, tokens: list[str], reasons: dict, delete, spend: dict | None = None,
           now: float | None = None) -> list[str]:
    """Jobs cancelled by the configuration (`cancelar: {id: motivo}`): a running Kaggle job's notebook is deleted (its
    session frees one of our 2), its week counts the hours it really ran (not its estimate, which would hold the
    quota), and the job ends as «error» with the reason; a job never launched just ends."""
    done = []
    for jid in tokens:
        st = state.get(jid) or {}
        if st.get("estado") in ("hecho", "error"):
            continue
        if st.get("estado") == "en_marcha" and st.get("donde") == "kaggle":
            delete(st.get("cuaderno") or notebook_slug(jid))
            if spend is not None and now is not None:
                for w in spend.get("kaggle", {}).values():
                    r = w.get("trabajos", {}).get(jid)
                    if r is not None:          # one that never started used nothing
                        r["horas"] = round((now - float(st.get("lanzado_ts", now))) / 3600, 2) if st.get("arranco") else 0.0
        state[jid] = {**st, "estado": "error", "resultado": {"nota": f"cancelado: {reasons.get(jid, '')}"}}
        done.append(jid)
    return done


def restart(state: dict, spend: dict, tokens: list[str], done: list[str]) -> list[str]:
    """Jobs to start again (config `reiniciar: ["<id>#<n>", ...]`), once per token: its state (not a finished «hecho») and its
    reservation of Kaggle hours are dropped, so the queue plans it again. Returns the tokens applied now."""
    applied = []
    for tok in tokens or []:
        jid = str(tok).split("#")[0]
        if tok in done or state.get(jid, {}).get("estado") == "hecho":
            continue
        state.pop(jid, None)
        for w in spend.get("kaggle", {}).values():
            w.get("trabajos", {}).pop(jid, None)
        applied.append(tok)
    return applied


def plan(jobs: list[dict], state: dict, spend: dict, sources: dict, now: float,
         hold_matches: str = "") -> list[tuple[str, str, str]]:
    """The jobs to launch now: [(id, source, reason)]. `sources`: {name: {"ok": bool, "motivo": str}} (Kaggle and the PC
    say whether they can take work; Modal's room comes from the spend). Pending jobs in queue order; one whose «tras»
    is not done yet waits; a whole match needs `aprobado`; a launched job reserves its estimate at once, so two jobs
    never count the same dollars."""
    out, room, kroom = [], modal_room(spend, now), kaggle_room(spend, now, state)
    kaggle = dict(sources.get("kaggle", {}))
    # 15-11: a match's 10-min test checks the code that match will run with, so it waits with its match (a test run
    # now would be repeated after the change it waits for); tests of no match (experiments) are not held
    match_tests = {t for j in jobs if j["accion"] == "partido" for t in [j.get("tras"), *(j.get("espera_tambien") or [])] if t}
    for j in jobs:
        st = state.get(j["id"], {})
        if st.get("estado") in ("en_marcha", "revisar", *FINAL):
            continue
        # 21-11 (#311): «espera_tambien», more jobs it waits for without running on their outputs (a match's GPU part
        # waits for its 10-min test while its CPU part runs before it); «tras» stays the part whose outputs it uses
        deps = [d for d in [j.get("tras"), *(j.get("espera_tambien") or [])] if d]
        waiting = [d for d in deps if state.get(d, {}).get("estado") != "hecho"]
        if waiting:
            out.append((j["id"], "", "espera a " + ", ".join(f"{d} ({state.get(d, {}).get('estado', 'pendiente')})"
                                                             for d in waiting)))
            continue
        if j["accion"] == "inventario":                # 05-12 (#314): our Kaggle notebooks, read in this pass
            out.append((j["id"], "github", "se mira en esta vuelta"))
            continue
        if j["accion"] == "leer":                      # R52: no GPU, no Modal credit: this pass reads the files
            out.append((j["id"], "github", "se lee en esta vuelta"))
            continue
        if j["accion"] == "comparar":                  # T9: no GPU, run by the queue itself in this pass
            waits = [x for x in (j.get("a"), j.get("b")) if not str(x).startswith("/")
                     and state.get(str(x), {}).get("estado") != "hecho"]
            out.append((j["id"], "", f"espera a {', '.join(waits)}") if waits else (j["id"], "github", "se compara en esta vuelta"))
            continue
        if j["accion"] == "investigar":                 # #304: a CPU session, apart from the GPU's hours and sessions
            k = sources.get("kaggle_cpu") or {}
            out.append((j["id"], "kaggle", "sesión de CPU: no gasta horas de GPU") if k.get("ok") else
                       (j["id"], "", f"sin capacidad: kaggle: {k.get('motivo', 'no disponible')}"))
            continue
        if j["accion"] == "partido" and not j.get("aprobado"):
            out.append((j["id"], "", "falta la aprobación del usuario (#262)"))
            continue
        if hold_matches and (j["accion"] == "partido" or (j["accion"] == "prueba" and j["id"] in match_tests)):
            out.append((j["id"], "", hold_matches))
            continue
        where = j.get("donde", "cualquiera")
        why = []
        for src in SOURCES:
            if where not in ("cualquiera", src):
                continue
            # 05-12 (#314): the application's review («medir» «app») also runs on Modal (cloud/modal_app.py revisar_app)
            # 06-12 (M6): and the F3Set validation (cloud/modal_app.py f3set), when Kaggle gives no GPU
            if src == "modal" and ((j["accion"] == "medir" and j.get("prueba") not in ("app", "f3set", "medidas"))
                                   or j.get("config")
                                   or j.get("etapas")):
                why.append("Modal: las partes de un trabajo (etapas) van en Kaggle" if j.get("etapas") else
                           "Modal: las pruebas de concepto van en Kaggle por ahora")
                continue
            if src == "modal":
                need = estimate_usd(j)
                if need <= room:
                    room -= need
                    out.append((j["id"], "modal", f"estimado {need:.2f} $, quedan {room:.2f} $ este mes"))
                    break
                why.append(f"Modal: quedan {room:.2f} $ este mes y necesita {need:.2f} $")
            elif src == "kaggle":
                need = estimate_h(j)
                if cpu_job(j):                         # T24: a CPU part, apart from the GPU's hours and sessions
                    kc = sources.get("kaggle_cpu") or {}
                    if kc.get("ok"):
                        out.append((j["id"], "kaggle", "sesión de CPU: no gasta horas de GPU"))
                        break
                    why.append(f"kaggle: {kc.get('motivo', 'no disponible')}")
                elif not kaggle.get("ok"):
                    why.append(f"kaggle: {kaggle.get('motivo', 'no disponible')}")
                elif need > kroom:
                    why.append(f"kaggle: quedan {kroom:.1f} h esta semana y necesita {need:.1f} h")
                else:
                    kroom -= need
                    free = int(kaggle.get("libres", 1)) - 1                       # T20: its 2 sessions at once
                    kaggle = {**kaggle, "libres": free} if free > 0 else \
                        {"ok": False, "motivo": f"sus {KAGGLE_SESSIONS} sesiones ocupadas (la última, {j['id']})"}
                    out.append((j["id"], "kaggle", f"previstas {need:.1f} h, quedan {kroom:.1f} h esta semana"))
                    break
            else:
                s = sources.get(src, {})
                if s.get("ok"):
                    out.append((j["id"], src, s.get("motivo", "")))
                    break
                why.append(f"{src}: {s.get('motivo', 'no disponible')}")
        else:
            out.append((j["id"], "", "sin capacidad: " + "; ".join(why)))
    return out


def record_launch(state: dict, spend: dict, job: dict, source: str, call: str, now: float):
    tries = int(state.get(job["id"], {}).get("intentos", 0)) + 1 if state.get(job["id"], {}).get("estado") == "en_marcha" else 1
    state[job["id"]] = {"estado": "en_marcha", "donde": source, "llamada": call, "intentos": tries, "lanzado_ts": now,
                        "accion": job["accion"], "partido": job.get("partido", ""),
                        "inicio": time.strftime("%Y-%m-%d %H:%M", time.gmtime(now)),
                        "ruta": run_path(job, source)}
    if job.get("partido"):                        # T9: where its outputs are, for «comparar»
        state[job["id"]]["salida"] = output_of(job, source)
    if cpu_job(job):
        state[job["id"]]["cpu"] = True
    if source == "kaggle" and not cpu_job(job):                       # #304: a CPU session books no GPU hours
        w = spend.setdefault("kaggle", {}).setdefault(week(now), {"trabajos": {}})
        w.setdefault("trabajos", {}).setdefault(job["id"], {"estimado_h": estimate_h(job)})
    if source == "modal":
        m = spend.setdefault("modal", {}).setdefault(month(now), {"base_usd": 0.0, "trabajos": {}})
        m.setdefault("trabajos", {})[job["id"]] = {"estimado_usd": estimate_usd(job), "llamada": call}


def record_result(state: dict, spend: dict, job_id: str, result: dict, now: float):
    """A finished run (its estado.json): done or failed, and its real cost in the month it was launched."""
    st = state[job_id]
    st["estado"] = "hecho" if result.get("estado") == "hecho" else "error"
    serious = [f"{stage}: {code} ({(v or {}).get('nivel')})" for stage, fs in (result.get("fallos") or {}).items()
               for code, v in (fs or {}).items() if (v or {}).get("nivel") in SERIOUS]
    if st["estado"] == "hecho" and st.get("accion") == "prueba" and serious:
        st["estado"] = "revisar"
        result = {**result, "nota": "prueba con fallos graves: " + "; ".join(serious)}
    st["fin"] = time.strftime("%Y-%m-%d %H:%M", time.gmtime(now))
    st["resultado"] = {k: result.get(k) for k in ("estado", "nota", "coste_usd", "segundos", "codigos", "horas_kaggle")
                       if k in result}
    for m in spend.get("modal", {}).values():
        r = m.get("trabajos", {}).get(job_id)
        if r is not None and result.get("coste_usd") is not None and st.get("donde") != "kaggle":
            r["coste_usd"] = float(result["coste_usd"])
    for w in spend.get("kaggle", {}).values():
        r = w.get("trabajos", {}).get(job_id)
        if r is not None and result.get("horas_kaggle") is not None:
            r["horas"] = float(result["horas_kaggle"])
        elif r is not None and st.get("donde") == "kaggle" and not st.get("arranco"):
            r["horas"] = 0.0                 # R49: it ended (e.g. never started in Kaggle's queue) without running


def summary(jobs: list[dict], state: dict, spend: dict, decisions: list, now: float, pause: dict | None = None) -> str:
    waits = {i: why for i, src, why in decisions if not src}
    rows = ["# Cola de la nube", "", f"Última vuelta: {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(now))} · "
            f"Modal: quedan {modal_room(spend, now):.2f} $ de {CREDIT_USD:.0f} $ este mes (tope de la cola {CAP_USD} $) · "
            f"Kaggle: quedan {kaggle_room(spend, now, state):.1f} h de GPU esta semana (tope {KAGGLE_CAP_H:.0f} h"
            + (f"; Kaggle dice {spend['kaggle_real']['usadas_h']} h usadas de {spend['kaggle_real']['total_h']}, se "
               f"renueva {spend['kaggle_real']['renueva'][:16]}" if (spend.get("kaggle_real") or {}).get("usadas_h")
               is not None else "; cuenta propia") + ")", "",
            "| Trabajo | Acción | Partido | Estado | Dónde | Nota |", "|---|---|---|---|---|---|"]
    if pause and pause.get("en_pausa"):
        rows[4:4] = [f"**En pausa desde la aplicación ({pause.get('cuando', '')}):** no se lanza nada nuevo; lo que "
                     "está en marcha termina.", ""]
    for j in jobs:
        st = state.get(j["id"], {})
        note = waits.get(j["id"]) or (st.get("resultado") or {}).get("nota") or ""
        if not st.get("estado") and st.get("aviso"):
            note = f"{st['aviso']} ({note})" if note else st["aviso"]
        if st.get("estado") == "en_marcha" and st.get("kaggle"):
            note = f"Kaggle: {st['kaggle']}, intento {st.get('intentos', 1)}" + (f"; {st['nota']}" if st.get("nota") else "")
        if st.get("estado") == "en_marcha" and st.get("progreso"):
            note = f"{note} · {st['progreso']}" if note else st["progreso"]
        rows.append(f"| {j['id']} | {j['accion']} | {j.get('partido', '')} | {st.get('estado', 'pendiente')} | "
                    f"{st.get('donde', '')} | {note} |")
    return "\n".join(rows) + "\n"


SELF_CHECK = "/app/autocomprobacion.json"        # tennisbio.app.p0_api (tests/test_peticiones.py keeps them equal)


def app_round(store, state: dict, jobs: list[dict], now: float, before: dict | None = None) -> dict:
    """P0.5d (docs/p0_plan.md §3 ter): the application's requests (/app/peticiones/ on the volume) read and turned into
    the queue's own jobs (tennisbio.infra.peticiones). A video goes only when its match's whole analysis is done and the
    application has its results on the PC; `before` (the last pass's cola/app.json) says which went already. What is
    returned is also the answer the application shows (each match's wait, each refused request with its reason, the
    pause), written to cola/app.json."""
    from tennisbio.infra import peticiones as pt

    reqs = []
    for name in store.list(pt.FOLDER):
        r = store.read_json(f"{pt.FOLDER}/{name}")
        reqs.append((name, r if isinstance(r, dict) else {"tipo": None}))
    players = {f.stem for f in (Path(__file__).resolve().parents[1] / "config" / "players").glob("*.yaml")}
    first = pt.interpret(reqs, players=players)
    analysed = {j["partido"] for j in first["trabajos"] if j["id"] == f"{pt.PREFIX}{j['partido']}"     # its last part
                and state.get(j["id"], {}).get("estado") == "hecho"}
    out = pt.interpret(reqs, analysed=analysed, players=players)
    have = {j["id"] for j in jobs}
    out["trabajos"] = [j for j in out["trabajos"] if j["id"] not in have]        # Claude's own jobs keep their ids
    gone = set((before or {}).get("borrados") or [])
    videos = {e["id"]: e["video"] for e in out["partidos"]}
    for m in out["borrar"]:
        if m not in gone and store.delete(f"/videos/{videos[m]}"):
            gone.add(m)
    out["borrados"] = sorted(gone)
    out["hora"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(now))
    # 21-11 (#310): the window's own check on the user's PC (tennisbio.app.p0_api.ApiVentana.autocomprobacion), so
    # Claude reads in nube-logs whether the application works there, without asking anything (only counts, no images)
    check = store.read_json(SELF_CHECK)
    if isinstance(check, dict):
        out["autocomprobacion"] = check
    return out


def explain_errors(state: dict, read, limit: int = 6) -> list[str]:
    """22-11 (#312, B7/B8: every job in error says why; the audit's queue check fails on a silent one): a job in error
    with no reason gets one, read once from the end of its run's log (nube.failure_reason); sinner_b2 died of a
    segmentation fault and its state said nothing. At most `limit` reads a pass; a job whose log cannot be read is
    marked so and not read again."""
    import nube

    done = []
    for jid, st in state.items():
        if len(done) >= limit:
            break
        res = st.get("resultado") if isinstance(st, dict) else None
        if not isinstance(st, dict) or st.get("estado") != "error" or not st.get("ruta") or st.get("motivo_leido") \
                or (isinstance(res, dict) and res.get("nota")):
            continue
        st["motivo_leido"] = True
        try:
            text = read(st["ruta"].rsplit("/", 1)[0] + "/log.txt").decode("utf-8", errors="replace")
        except Exception as e:  # noqa: BLE001 — no log on the volume: said as the reason (never silent)
            text, why = "", f"sin registro en el volumen ({type(e).__name__})"
        else:
            why = nube.failure_reason(text[-200_000:], (res or {}).get("codigo") if isinstance(res, dict) else None)
        st["resultado"] = {**(res if isinstance(res, dict) else {}), "nota": f"(de su registro) {why}"}
        done.append(jid)
    return done


def _read(vol, path: str) -> bytes:
    return b"".join(vol.read_file(path.lstrip("/")))


def nube_registry(pc: list[dict], app: list[dict]) -> list[dict]:
    """The PC's list of matches and the application's (P0.5d): a match in both is the PC's (it was there first)."""
    import nube

    return nube.registry(pc, app)


def matches_on_volume(vol) -> list[dict]:
    """The PC's list of matches as uploaded to the volume (pc/registro_partidos.json): id, opponent, and whether the
    cloud analysed it (its manifest has the fine pass); what the queue's «partido» must name."""
    try:
        registry = json.loads(_read(vol, "pc/registro_partidos.json").decode("utf-8"))
    except Exception as e:                                       # the list is not there: say it, check nothing
        print(f"sin la lista de partidos del PC en el volumen ({type(e).__name__})")
        return []
    try:                                                         # P0.5d: and those added in the application
        registry = nube_registry(registry, json.loads(_read(vol, "app/registro_partidos.json").decode("utf-8")))
    except Exception:  # noqa: BLE001 — esperado: none added yet
        pass
    out = []
    for m in registry:
        try:
            done = "fine" in json.loads(_read(vol, f"output/{m['id']}/manifest.json").decode("utf-8"))
        except Exception:
            done = False
        out.append({"id": str(m["id"]), "rival": str(m.get("rival") or ""), "analizado": done,
                    "video": str(m.get("video") or "")})
    return out


AUDIT_ON_VOLUME = "/output/auditoria/auditoria.json"     # cloud/kaggle/correr.report (and modal_app.informe)


def accepted_matches(audit: dict, ids: list[str]) -> list[str]:
    """T22 (#312, point 4): the matches the latest cloud audit accepts: their stage outputs and their faults by level
    both «ok», and no unmet check («falta») that names them (e.g. «Etapas con errores: zheng…: fine»)."""
    items = [i for i in (audit.get("items") or []) if isinstance(i, dict)]
    out = []
    for m in ids:
        own = [i for i in items if i.get("name") in (f"Partido {m}: salida de cada etapa", f"Fallos por niveles: {m}")]
        bad = [i for i in items if i.get("status") == "falta" and m in f"{i.get('name', '')} {i.get('detail', '')}"]
        if len(own) == 2 and all(i.get("status") == "ok" for i in own) and not bad:
            out.append(m)
    return out


def delete_accepted_videos(store, catalog: list[dict], gone: set) -> list[str]:
    """T22 (CLAUDE.md req. 10: the user only uploads the videos, which are deleted when done; the broadcasts' rights):
    the video of each analysed match the latest cloud audit accepts is deleted from the volume, once (its results stay:
    they are in /output). Switched on by `borrar_videos_aceptados: true` in config/cola_nube.yaml, after the 6 matches
    (until then they may still be analysed again)."""
    audit = store.read_json(AUDIT_ON_VOLUME)
    if not isinstance(audit, dict):
        return []
    video = {c["id"]: c.get("video") for c in catalog if c.get("analizado")}
    done = []
    for m in accepted_matches(audit, sorted(video)):
        if m not in gone and video[m] and store.delete(f"/videos/{video[m]}"):
            gone.add(m)
            done.append(m)
    return done


def _load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _sources(repo: Path, queue: dict | None = None, state: dict | None = None) -> dict:
    """Kaggle and the PC: whether each can take work now. Kaggle: its keys in the environment, switched on in the queue
    (`kaggle_activo`, after its 10-minute test gave the same as Modal's) and a free session of its KAGGLE_SESSIONS;
    the PC: never (#284)."""
    queue, state = queue or {}, state or {}
    busy = [i for i, st in state.items() if st.get("estado") == "en_marcha" and st.get("donde") == "kaggle"
            and not cpu_job(st)]                            # #304: a CPU session holds none of the GPU's
    cpu = {"ok": True, "motivo": ""}
    if not (os.environ.get("KAGGLE_API_TOKEN") and os.environ.get("KAGGLE_USERNAME")):
        k = cpu = {"ok": False, "motivo": "sin sus claves en GitHub"}
    elif not queue.get("kaggle_activo"):
        k = cpu = {"ok": False, "motivo": "aún no activado en la cola (antes, su prueba de 10 min frente a la de Modal)"}
    elif len(busy) >= KAGGLE_SESSIONS:
        k = {"ok": False, "motivo": f"ocupado con {', '.join(busy)}"}
    else:
        k = {"ok": True, "motivo": "", "libres": KAGGLE_SESSIONS - len(busy)}
    return {"kaggle": k, "kaggle_cpu": cpu, "pc": {"ok": False, "motivo": "no se usa (decisión del usuario, 14-11, #284)"}}


def _kaggle(args: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "cloud/kaggle/cuaderno.py", *args], capture_output=True, text=True)


LAST_REFUSAL = {"text": ""}


def kaggle_launch(job: dict, slug: str | None = None) -> bool:
    """The Modal key into the private dataset, then the notebook with this job (cloud/kaggle/cuaderno.py). A test keeps
    its results apart (/kaggle_pruebas), never over a test made by Modal."""
    extra = (["--salida-remota", run_path(job, "kaggle").rsplit("/", 1)[0], "--output-remoto", output_root(job, "kaggle")]
             + (["--previa"] if job.get("junto_a") else [])
             if job["accion"] == "prueba" else
             ["--salida-remota", run_path(job, "kaggle").rsplit("/", 1)[0]]
             if job["accion"] == "partido" and job.get("etapas") else
             (["--salida-remota", run_path(job, "kaggle").rsplit("/", 1)[0], "--prueba", job.get("prueba", "")]
              + (["--urls", str(job["urls"])] if job.get("urls") else []))
             if job["accion"] == "medir" else
             ["--salida-remota", run_path(job, "kaggle").rsplit("/", 1)[0], "--urls", str(job.get("urls") or ""), "--cpu"]
             + (["--cada", str(job["cada"])] if job.get("cada") else [])
             if job["accion"] == "investigar" else
             ["--salida-remota", run_path(job, "kaggle").rsplit("/", 1)[0], "--cpu"]    # 21-11 (P0.5e): CPU only
             if job["accion"] == "informe" else [])
    if job.get("config"):                            # T5: a test of other settings (proof of concept on the whole clip)
        extra += ["--config", json.dumps(job["config"], ensure_ascii=False)]
    if job.get("base") and job.get("accion") == "medir":    # #307: the reference test whose outputs it measures on
        extra += ["--base", str(job["base"])]
    if job.get("compilaciones") and job.get("accion") == "medir":   # 28-11 (B4): F3Set, some compilations only
        extra += ["--compilaciones", str(job["compilaciones"])]
    if job.get("etapas"):                            # T24: one part of a test or a match
        extra += ["--etapas", ",".join(job["etapas"])]
        if job.get("tras"):                  # v31_c: a later part runs its stages on what the earlier part made
            extra += ["--sobre-lo-hecho"]
    if job.get("cpu") is True:
        extra += ["--cpu"]
    elif job.get("maquina"):                               # 21-11: the P100 when the T4s are queued for hours
        extra += ["--maquina", str(job["maquina"])]
    for args in (["clave"], ["lanzar", "--accion", job["accion"], "--partido", job.get("partido", ""),
                             "--commit", os.environ.get("GITHUB_SHA", ""), "--slug", slug or notebook_slug(job["id"]), *extra]):
        r = _kaggle(args)
        print(r.stdout[-1500:], r.stderr[-1500:])
        refused = push_refused(r.stdout + r.stderr)
        if r.returncode or refused:
            LAST_REFUSAL["text"] = refused or f"falló «{args[0]}» (código {r.returncode})"
            return False
    return True


# a notebook Kaggle runs, waits to run or ran for this job; not «error»: a push Kaggle refused («Maximum batch GPU session
# count») leaves its notebook in «error» (sinner_b, 21-11 23:31) and that is no run of the job
ADOPT = ("running", "queued", "complete")


def kaggle_start(job: dict, state: dict, spend: dict, now: float, since: float) -> str:
    """Start a Kaggle job: «adoptado» | «lanzado» | «rechazado». 21-11 23:01: a pass pushed sinner_b and F3Set's notebooks
    and then fell over (a comparison's import) before saving its state; the next passes did not know them and pushed
    them again («Maximum batch GPU session count of 2 reached»): once they ended, the queue would have run them twice.
    So a job never recorded whose notebook Kaggle already has is adopted, as launched by that pass (`since`, the last
    pass that saved its state, so its estado.json is taken as this launch's: fresh); otherwise it is pushed."""
    jid, slug = job["id"], notebook_slug(job["id"])
    kst = kaggle_status(jid, slug)
    if kst in ADOPT:
        record_launch(state, spend, job, "kaggle", "kaggle", since)
        state[jid].update(cuaderno=slug, adoptado=f"ya estaba en Kaggle («{kst}»): una vuelta anterior lo lanzó sin "
                                                  "guardar su estado")
        return "adoptado"
    if kaggle_launch(job):
        record_launch(state, spend, job, "kaggle", "kaggle", now)
        state[jid]["cuaderno"] = slug
        return "lanzado"
    state.setdefault(jid, {})["aviso"] = f"Kaggle no lo aceptó: {LAST_REFUSAL['text']}"     # launched again next pass
    return "rechazado"


def push_refused(text: str) -> str:
    """Kaggle's refusal of a push, which its CLI prints with exit code 0 (14-11: «Kernel push error: Maximum batch GPU
    session count of 2 reached.» was taken for a launch for two hours)."""
    m = re.search(r"(Kernel push error:[^\n]*|push error[^\n]*|Maximum batch GPU session count[^\n]*)", text, re.I)
    return m.group(1).strip() if m else ""


def notebook_slug(job_id: str, attempt: int = 1) -> str:
    """The job's own Kaggle notebook (cloud/kaggle/cuaderno.slug_for). R45 (14-11): a relaunch after a stuck queue
    gets a new notebook (`-2`, `-3`, …): the racket's proof of concept stayed «queued» for 3 relaunches under the same
    name while other jobs started at once (behind the deleted notebook's session, most likely)."""
    sys.path.insert(0, str(Path(__file__).resolve().parent / "kaggle"))
    import cuaderno

    return cuaderno.slug_for(job_id if attempt <= 1 else f"{job_id}-{attempt}")


KAGGLE_RAW: dict[str, str] = {}             # 21-11: Kaggle's whole answer per job, kept in its state when queued


def kaggle_status(job_id: str, slug: str | None = None) -> str:
    sys.path.insert(0, str(Path(__file__).resolve().parent / "kaggle"))
    import cuaderno

    r = _kaggle(["estado", "--slug", slug or notebook_slug(job_id)])
    KAGGLE_RAW[job_id] = (r.stdout + r.stderr).strip()[-400:]
    return cuaderno.status_of(r.stdout + r.stderr)


def main(argv: list[str] | None = None) -> int:
    import yaml

    ap = argparse.ArgumentParser(description="la cola de la nube (paso 8)")
    ap.add_argument("--cola", type=Path, default=Path("config/cola_nube.yaml"))
    ap.add_argument("--logs", type=Path, required=True, help="la rama nube-logs, ya descargada")
    ap.add_argument("--en-seco", action="store_true", help="decide y escribe el estado sin lanzar ni consultar nada")
    ap.add_argument("--avisos", type=Path, help="#291: aquí, lo que necesita a Claude (el flujo lo comenta en el PR buzón)")
    ap.add_argument("--peticiones", type=Path, help="P0.5d: una carpeta local con app/peticiones/ (en seco; si no, el volumen)")
    a = ap.parse_args(argv)
    now = time.time()
    queue = yaml.safe_load(a.cola.read_text(encoding="utf-8")) or {}
    jobs = queue.get("trabajos") or []
    d = a.logs / "cola"
    d.mkdir(parents=True, exist_ok=True)
    state, spend = _load(d / "estado.json", {}), _load(d / "gasto.json", {})
    since = float((_load(d / "vuelta.json", {}) or {}).get("ts") or now - 600)     # the last pass that saved its state
    before = json.loads(json.dumps(state))             # #291: what changed in this pass wakes Claude (avisos)
    set_base(spend, queue.get("gasto_modal_base") or {})
    done_f = d / "reinicios.json"
    done = _load(done_f, [])
    cancels = queue.get("cancelar") or {}
    vol = None
    if not a.en_seco:
        import modal

        vol = modal.Volume.from_name(VOLUME)
    import almacen
    from tennisbio.infra.storage import LocalStorage

    store = almacen.ModalStorage(vol, VOLUME) if vol is not None else LocalStorage(a.peticiones) if a.peticiones else None
    app = None
    if store is not None:                                # P0.5d: what the user did in the application
        try:
            app = app_round(store, state, jobs, now, _load(d / "app.json", {}))
        except Exception as e:  # noqa: BLE001 — the application's part never stops Claude's queue; said in its answer
            print(f"cola: peticiones de la aplicación ({type(e).__name__}: {e})")
            app = {"trabajos": [], "cancelar": {}, "pausa": None, "partidos": [], "errores": [["(todas)", str(e)[:200]]],
                   "esperas": {}, "borrados": (_load(d / "app.json", {}) or {}).get("borrados", [])}
        jobs = jobs + app["trabajos"]
        cancels = {**cancels, **app["cancelar"]}
        for name, why in app["errores"]:
            print(f"cola: petición {name}: {why}")
    for jid in cancel(state, list(cancels), cancels,
                      (lambda slug: print("cola: borrar", slug, _kaggle(["borrar", "--slug", slug]).returncode))
                      if not a.en_seco else (lambda slug: None), spend, now):
        print(f"cola: {jid} cancelado ({cancels[jid]})")
    for tok in restart(state, spend, queue.get("reiniciar") or [], done):
        print(f"cola: {tok.split('#')[0]} empieza de nuevo ({tok})")
        done.append(tok)
    done_f.write_text(json.dumps(done, ensure_ascii=False), encoding="utf-8")
    bad = check_queue(jobs)
    for b in bad:
        print("cola:", b)
    bad_ids = {b.split(":")[0] for b in bad}
    jobs = [j for j in jobs if j.get("id") and j["id"] not in bad_ids]
    by_id = {j["id"]: j for j in jobs}
    if not a.en_seco:
        for name, rows in (("registro_partidos.json", (app or {}).get("partidos")),   # the application's matches and
                           ("personas.json", (app or {}).get("personas"))):           # people, for the cloud (nube)
            if rows:
                f = d / "app_registro" / name
                f.parent.mkdir(exist_ok=True)
                f.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
                store.put_files([f], f.parent, "/app")
        catalog = matches_on_volume(vol)                 # the matches the cloud knows, and which are analysed
        (d / "partidos.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=1), encoding="utf-8")
        if queue.get("borrar_videos_aceptados") and app is not None and store is not None:     # T22, when switched on
            gone = set(app.get("borrados") or [])
            for m in delete_accepted_videos(store, catalog, gone):
                print(f"cola: vídeo de {m} borrado del volumen (partido aceptado en la auditoría)")
            app["borrados"] = sorted(gone)
        known = {m["id"] for m in catalog}
        for j in jobs:                                   # a match the cloud does not know is never launched
            if j.get("partido") and known and j["partido"] not in known and state.get(j["id"], {}).get("estado") is None:
                state[j["id"]] = {"estado": "error", "resultado": {"nota": f"{j['partido']} no está en los partidos de la nube"}}
        for jid, st in list(state.items()):              # 1. running jobs: finished, stuck, or going on?
            if st.get("estado") != "en_marcha" or st.get("donde") not in ("modal", "kaggle"):
                continue
            try:
                res = json.loads(b"".join(vol.read_file(st["ruta"].lstrip("/"))).decode("utf-8"))
            except Exception as e:                       # not written yet: still starting
                print(f"{jid}: sin estado todavía ({type(e).__name__})")
                res = None
            if res is not None and not fresh(res, st):      # an older run's estado.json in the same folder
                print(f"{jid}: el estado que hay es de antes de este lanzamiento")
                res = None
            if res and res.get("progreso"):                 # 14-11: where it is now (stage and %), for the summary
                now_used = f"; {res['recursos_ahora']}" if res.get("recursos_ahora") else ""
                if res.get("inactiva_desde"):               # 22-11: since when its machine does nothing
                    now_used += f"; máquina parada desde las {time.strftime('%H:%M', time.gmtime(float(res['inactiva_desde'])))}"
                st["progreso"] = f"{res['progreso']} ({res.get('actualizado', '')}{now_used})"
            if st["donde"] == "kaggle" and jid in by_id:
                kst = kaggle_status(jid, st.get("cuaderno"))
                st["kaggle"] = f"{kst} ({time.strftime('%H:%M', time.gmtime(now))})"
                if kst == "queued":              # 21-11: why it waits, in Kaggle's own words (F3Set queued for hours)
                    st["kaggle_detalle"] = KAGGLE_RAW.get(jid, "")
                note_start(st, kst, now)
                print(f"{jid}: Kaggle dice «{kst}»; lanzado hace {(now - float(st.get('lanzado_ts', now))) / 60:.0f} min, "
                      f"intento {st.get('intentos', 1)}")
                newer = any(isinstance(o, dict) and o is not st and o.get("donde") == "kaggle" and o.get("arranco")
                            and float(o.get("lanzado_ts", 0)) > float(st.get("lanzado_ts", 0)) for o in state.values())
                act, why = kaggle_step(st, kst, res, now, newer)
                if act == "relanzar":
                    print(f"{jid}: {why}: se lanza otra vez")
                    # #290: its stuck notebook is deleted first (frees its session); 22-11: a running one too (an idle
                    # session uses GPU quota until Kaggle's 12 h)
                    if kst in ("queued", "running"):
                        r = _kaggle(["borrar", "--slug", st.get("cuaderno") or notebook_slug(jid)])
                        print(f"{jid}: cuaderno atascado borrado ({r.returncode}) {r.stdout[-300:]} {r.stderr[-300:]}")
                    new_slug = notebook_slug(jid, int(st.get("intentos", 1)) + 1)       # R45: a new notebook
                    if kaggle_launch(by_id[jid], new_slug):
                        record_launch(state, spend, by_id[jid], "kaggle", "kaggle", now)
                        state[jid]["cuaderno"] = new_slug
                        state[jid]["nota"] = why
                        if why.startswith(IDLE_TAG):     # once: a second idle session is an error (kaggle_step)
                            state[jid]["parada"] = True
                    continue
                if act == "error":
                    record_result(state, spend, jid, {"estado": "error", "nota": why}, now)
                    continue
            if res and res.get("estado") in FINAL:
                record_result(state, spend, jid, res, now)
                print(f"{jid}: {res.get('estado')} ({res.get('coste_usd')} $, {res.get('horas_kaggle')} h de Kaggle)")
    mark_experiments(d, queue.get("experimentos") or [])
    if not a.en_seco:
        explain_errors(state, lambda path: _read(vol, path))
        copy_poc_results(vol, state, d)
        copy_research(vol, state, d)
        refresh_estimates(state, spend, by_id)          # R49: reservations with today's measured rate
        real = kaggle_quota() if queue.get("kaggle_activo") else None
        if real:                                         # R49: Kaggle's own counter decides the room
            spend["kaggle_real"] = {**real, "ts": now}
    decisions = plan(jobs, state, spend, _sources(Path.cwd(), queue, state), now, str(queue.get("partidos_en_espera") or ""))
    if app:
        from tennisbio.infra import peticiones

        decisions = peticiones.paused_decisions(decisions, app["pausa"])
    launched = 0
    for jid, src, why in decisions:
        print(f"{jid}: {'→ ' + src if src else 'espera'} · {why}")
        if not src or a.en_seco:
            continue
        j = by_id[jid]
        if src == "github":                              # T9: a comparison, here and now (no GPU); R52: a reading
            try:
                if j["accion"] == "inventario":
                    inventory_job(j, state, d, now)
                else:
                    (read_job if j["accion"] == "leer" else compare_job)(vol, j, state, d, now)
            except Exception as e:  # noqa: BLE001 — 21-11 23:01: one comparison's failure lost the whole pass's state
                print(f"{jid}: falló en la cola ({type(e).__name__}: {e}); se intenta otra vez en la próxima vuelta")
                state.setdefault(jid, {})["aviso"] = f"falló en la cola: {type(e).__name__}: {str(e)[:200]}"
            continue
        if src == "kaggle":
            r = kaggle_start(j, state, spend, now, since)
            print(f"{jid}: {r}" + (f" ({state[jid].get('adoptado')})" if r == "adoptado" else ""))
            continue
        if src != "modal":
            continue
        import modal

        if launched == 0:
            import subprocess
            subprocess.run(["modal", "deploy", "cloud/modal_app.py"], check=True)
        if j["accion"] == "informe":
            call = modal.Function.from_name(APP, "informe").spawn(tag=j.get("tag") or j["id"])
        elif j["accion"] == "medir" and j.get("prueba") == "f3set":       # 06-12 (M6): F3Set with today's code
            call = modal.Function.from_name(APP, "f3set").spawn(tag=j["id"], matches=str(j.get("compilaciones") or ""))
        elif j["accion"] == "medir" and j.get("prueba") == "medidas":     # 06-12 (#44): measures from the saved windows
            call = modal.Function.from_name(APP, "medidas").spawn(tag=j["id"], sondear=bool(j.get("sondear", True)),
                                                                   partidos=str(j.get("partidos") or ""))
        elif j["accion"] == "medir":             # 05-12 (#314): the application's review, in the run folder Kaggle's uses
            call = modal.Function.from_name(APP, "revisar_app").spawn(run_path(j, "modal").rsplit("/", 1)[0])
        else:
            call = modal.Function.from_name(APP, j["accion"]).spawn(j["partido"])
        record_launch(state, spend, j, "modal", call.object_id, now)
        launched += 1
    for jid, st in state.items():                         # T3: each job's match, for the audit's «Cola de la nube»
        if jid in by_id and isinstance(st, dict):
            st.setdefault("partido", by_id[jid].get("partido", ""))
    idle = "" if a.en_seco else idle_notice(state, spend, _sources(Path.cwd(), queue, state), now,
                                            bool((app or {}).get("pausa")), jobs)
    (d / "estado.json").write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "gasto.json").write_text(json.dumps(spend, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "estado.md").write_text(summary(jobs, state, spend, decisions, now, (app or {}).get("pausa")), encoding="utf-8")
    if app is not None:                                   # P0.5d: the application's answer (also on the volume, /cola/)
        (d / "app.json").write_text(json.dumps({k: v for k, v in app.items() if k not in ("trabajos", "cancelar")},
                                               ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "vuelta.json").write_text(json.dumps({"ts": now, "hora": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(now)),
                                               "trabajos": len(jobs)}, ensure_ascii=False), encoding="utf-8")
    if not a.en_seco:
        upload_state(vol, d)
    if a.avisos:
        msg = wake_message(events(before, state) + ([idle] if idle else []), now)
        a.avisos.write_text(msg, encoding="utf-8")
        print(f"cola: {'avisos para Claude' if msg else 'nada que avisar'}")
    return 0


WAKE_STATES = ("hecho", "error", "revisar")
# 21-11 (the user: «¿por qué has estado parado y no has encolado trabajos?»): Kaggle's GPU sessions stood idle 1 h 40 min
# with 26 h of the week left, because Claude stopped after a result instead of queuing the plan's next task. The queue
# now says so in the mailbox: a free GPU session with quota left wakes Claude, and again every IDLE_REMIND_S
IDLE_REMIND_S = 2 * 3600
IDLE_MIN_H = 1.0


def _gpu_job_coming(jobs: list[dict], state: dict) -> bool:
    """A Kaggle GPU job not started yet that waits only on a job now running (a test's GPU part after its CPU part):
    the free session is about to be taken (21-11: the first notice came while v36_b waited for v36_a)."""
    for j in jobs:
        st = state.get(j.get("id")) or {}
        if j.get("donde") == "kaggle" and not cpu_job(j) and st.get("estado", "pendiente") == "pendiente" \
                and (state.get(j.get("tras") or "") or {}).get("estado") == "en_marcha":
            return True
    return False


def idle_notice(state: dict, spend: dict, sources: dict, now: float, paused: bool = False,
                jobs: list[dict] | None = None) -> str:
    """The mailbox line when a Kaggle GPU session is free and the week has at least IDLE_MIN_H left ('' otherwise,
    when the application paused the queue and when a GPU job is about to take it). Repeated every IDLE_REMIND_S while
    it stays so (spend['aviso_ocioso_ts'], cleared when both sessions are busy, so the next free one is said at once)."""
    k = sources.get("kaggle") or {}
    if not k.get("ok"):
        if str(k.get("motivo", "")).startswith("ocupado"):
            spend.pop("aviso_ocioso_ts", None)
        return ""
    room = kaggle_room(spend, now, state)
    # 05-12 (#313, the user: the fewest tokens): said once per free stretch, not every IDLE_REMIND_S (each line woke the
    # session every 2 h with nothing to do, 22-11 to 29-11); cleared when both sessions are busy, as before
    if paused or room < IDLE_MIN_H or spend.get("aviso_ocioso_ts") or _gpu_job_coming(jobs or [], state):
        return ""
    spend["aviso_ocioso_ts"] = now
    n = k.get("libres", KAGGLE_SESSIONS)
    return (f"Kaggle: {n} de {KAGGLE_SESSIONS} sesiones de GPU libres y quedan {room:.1f} h esta semana: encolar la "
            "tarea siguiente del plan (docs/estado_proyecto.md)")


def events(before: dict, after: dict) -> list[str]:
    """#291 (the user: wake Claude at once, no polling, no tokens while nothing happens): what in this pass needs
    Claude — a job that has just finished, failed or stopped in «revisar», and a launch Kaggle refused (new reason)."""
    out = []
    for jid, st in after.items():
        if not isinstance(st, dict):
            continue
        old = before.get(jid) or {}
        if st.get("estado") in WAKE_STATES and st.get("estado") != old.get("estado"):
            note = (st.get("resultado") or {}).get("nota") or ""
            out.append(f"`{jid}` → **{st['estado']}**" + (f": {note[:300]}" if note else ""))
        elif st.get("aviso") and st.get("aviso") != old.get("aviso"):
            out.append(f"`{jid}` → aviso: {st['aviso'][:300]}")
    return out


def wake_message(lines: list[str], now: float) -> str:
    """The comment on the mailbox pull request ('' when nothing needs Claude: then nothing is posted)."""
    if not lines:
        return ""
    when = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(now))
    return (f"Cola de la nube, {when}: {len(lines)} cambio(s) que necesitan a Claude\n\n" + "\n".join(f"- {x}" for x in lines)
            + "\n\nEstado completo: rama `nube-logs`, `cola/estado.md`.\n")


QUEUE_FILES = ("estado.json", "gasto.json", "vuelta.json", "estado.md", "app.json")
REPORT_LOG_MAX = 15 * 1024 * 1024        # a report page larger than this stays only on the volume


def mark_experiments(logs: Path, ids: list[str]) -> list[str]:
    """R51 (15-11): comparisons of different settings or models on purpose (quality and model experiments) are not
    equivalence checks: their files say «experimento» and the audit's «Equivalencia entre infraestructuras» skips
    them (queue key `experimentos`, for the ones made before the job field existed)."""
    done = []
    for jid in ids:
        f = logs / "comparaciones" / f"{jid}.json"
        if f.exists():
            d = json.loads(f.read_text(encoding="utf-8"))
            if not d.get("experimento"):
                d["experimento"] = True
                f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
                done.append(jid)
    return done


def copy_poc_results(vol, state: dict, logs: Path) -> list[str]:
    """14-11: every finished proof of concept's measurement («poc» of its estado.json on the volume) also in nube-logs
    (cola/pruebas/<id>.json), and every finished test's and match's time and resources by stage
    (cola/ejecuciones/<id>.json), where Claude reads them without Modal's keys; once per job, the finished ones too."""
    out = []
    for jid, st in state.items():                         # 15-11 (#297): a report's audit (and its page, if small)
        if isinstance(st, dict) and st.get("accion") == "informe" and st.get("estado") in FINAL and st.get("ruta"):
            dest = logs / "informes" / jid
            if not dest.exists():
                import almacen

                store, base = almacen.ModalStorage(vol, VOLUME), st["ruta"].rsplit("/", 1)[0]
                # 15-11: the report page stays on the private volume (the repository is public); only the audit here
                for name, limit in (("auditoria.md", None), ("auditoria.json", None)):
                    data = store.read_bytes(f"{base}/{name}")
                    if data is not None and (limit is None or len(data) <= limit):
                        dest.mkdir(parents=True, exist_ok=True)
                        (dest / name).write_bytes(data)
                if dest.exists():
                    out.append(jid)
    for jid, st in state.items():
        if not isinstance(st, dict) or st.get("accion") not in ("medir", "prueba", "partido", "investigar") \
                or st.get("estado") not in (*FINAL, "revisar") or not st.get("ruta"):
            continue
        f = logs / ("pruebas" if st["accion"] in ("medir", "investigar") else "ejecuciones") / f"{jid}.json"
        if f.exists() and (st["accion"] != "medir" or "resultado" in (_read_local_json(f) or {})):
            continue        # 06-12: a «medir» copied before its per-match verdict was kept is copied once more
        res = _read_json(vol, st["ruta"])
        if res is None:
            continue
        f.parent.mkdir(parents=True, exist_ok=True)
        # 06-12 (#44): the measures job's per-match verdict (from the cache or not, clips, stale caches) is kept
        keep = (("estado", "poc", "resultado", "kaggle", "horas_kaggle", "nota") if st["accion"] == "medir" else
                ("estado", "investigacion", "kaggle", "horas_kaggle", "nota") if st["accion"] == "investigar" else
                # phase A (#287): where each second and each resource went, for every test and match
                ("estado", "segundos", "horas_kaggle", "coste_usd", "gpu", "etapas", "recursos", "recursos_por_etapa",
                 "modelos_en_cpu", "fallos", "sin_subir", "config", "config_local", "kaggle", "nota"))
        row = {k: res.get(k) for k in keep}
        if st["accion"] not in ("medir", "investigar"):   # R47: models on the CPU without an error, from its log
            import almacen
            import nube

            store = almacen.ModalStorage(vol, VOLUME)
            log = store.read_bytes(st["ruta"].rsplit("/", 1)[0] + "/log.txt")
            row["modelos_en_cpu_registro"] = nube.gpu_fallbacks(log.decode("utf-8", "replace")) if log else None
            for stage in ((res.get("config") or {}).get("perfil") or []):     # a CPU profile it was asked for
                prof = store.read_bytes(f"{st.get('salida', '')}/perfil_{stage}.txt") if st.get("salida") else None
                if prof:
                    (f.parent / f"{jid}_perfil_{stage}.txt").write_bytes(prof)
        f.write_text(json.dumps(row, ensure_ascii=False, indent=1), encoding="utf-8")
        out.append(jid)
    return out


def _read_local_json(f: Path):
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def copy_research(vol, state: dict, logs: Path, store=None) -> list[str]:
    """#304: a finished «investigar» job's folder (/runs/kaggle_<id>/investigacion: per video its info.json, what is
    said in dicho.txt and small frames) into nube-logs (cola/investigacion/<id>/), once; only texts and frames."""
    import shutil
    import tempfile

    import almacen

    out = []
    for jid, st in state.items():
        if not isinstance(st, dict) or st.get("accion") != "investigar" or st.get("estado") != "hecho" \
                or not st.get("ruta"):
            continue
        dest = logs / "investigacion" / jid
        if dest.exists():
            continue
        s = store or almacen.ModalStorage(vol, VOLUME)
        with tempfile.TemporaryDirectory() as t:
            try:
                s.get(st["ruta"].rsplit("/", 1)[0] + "/investigacion", Path(t))
            except Exception as e:  # noqa: BLE001 — said in the state; the next pass tries again
                st["aviso"] = f"no se pudo copiar su carpeta: {type(e).__name__}: {str(e)[:200]}"
                continue
            src = Path(t) / "investigacion"
            for f in sorted(src.rglob("*")) if src.exists() else []:
                if f.is_file() and f.suffix.lower() in RESEARCH_EXT:
                    (dest / f.relative_to(src)).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(f, dest / f.relative_to(src))
        if dest.exists():
            out.append(jid)
    return out


SAME = ("idéntica", "equivalente")


READ_ERRORS: dict = {}


def _read_json(vol, path: str):
    """A JSON file of the volume (the storage port's Modal adapter, cloud/almacen.py); None, with why in READ_ERRORS,
    when it is not there or is not JSON."""
    import almacen

    st = almacen.ModalStorage(vol, VOLUME)
    data = st.read_json(path)
    if data is None:
        READ_ERRORS[path] = getattr(st, "last_error", "no es JSON")
    return data


def read_job(vol, job: dict, state: dict, logs: Path, now: float) -> dict:
    """R52 (15-11): job «leer» — small text files of the volume (`rutas`) copied to nube-logs
    (cola/lecturas/<id>/<name>), so Claude can diagnose a run without Modal's keys; «hecho» when all were read."""
    import almacen

    store, dest = almacen.ModalStorage(vol, VOLUME), logs / "lecturas" / job["id"]
    got, missing = [], []
    for path in job["rutas"]:
        data = store.read_bytes(path)
        if data is None:
            missing.append(f"{path}: {getattr(store, 'last_error', 'no está')}")
            continue
        dest.mkdir(parents=True, exist_ok=True)
        name = path.strip("/").replace("/", "__")
        if job.get("filtro") and path.endswith((".log", ".txt")):   # 22-11: only the lines that matter of a long log
            import re as _re
            rx = _re.compile(str(job["filtro"]))
            data = "\n".join(ln for ln in data.decode("utf-8", errors="replace").splitlines() if rx.search(ln)).encode()
        # 22-11: of a long log, its end (where a run fails: sinner_b2 ended in «error» with no reason in its state)
        tail = len(data) > READ_MAX_BYTES and path.endswith((".log", ".txt"))
        (dest / name).write_bytes(data[-READ_MAX_BYTES:] if tail else data[:READ_MAX_BYTES])
        got.append(name + ((f" (sus últimos {READ_MAX_BYTES // 1024} KB)" if tail else f" (cortado a {READ_MAX_BYTES // 1024} KB)")
                           if len(data) > READ_MAX_BYTES else ""))
    st = {"estado": "hecho" if got and not missing else "error", "accion": "leer", "donde": "github",
          "fin": time.strftime("%Y-%m-%d %H:%M", time.gmtime(now)),
          "resultado": {"nota": "; ".join(([f"leídos: {', '.join(got)}"] if got else []) + ([f"faltan: {'; '.join(missing)}"] if missing else []))}}
    state[job["id"]] = st
    return st


def inventory_job(job: dict, state: dict, logs: Path, now: float, kaggle=None) -> dict:
    """05-12 (#314, the user: «¿tienes algo pendiente que limpiar y por eso no va?»): job «inventario» — every notebook of
    ours in the Kaggle account with Kaggle's own state (cloud/kaggle/cuaderno.py listar), to nube-logs
    (cola/kaggle_cuadernos.json). With `borrar_atascados`, the ones Kaggle has queued or running that no running job of
    the queue owns are deleted (#290: Claude may delete job notebooks, never tennisbio-cola)."""
    kaggle = kaggle or _kaggle
    r = kaggle(["listar"])
    rows = []
    for ln in (r.stdout or "").splitlines():
        try:
            rows.append(json.loads(ln))
        except ValueError:  # esperado: a line of the CLI's own output, not one of ours
            continue
    owned = {st.get("cuaderno") for st in state.values() if isinstance(st, dict) and st.get("estado") == "en_marcha"}
    gone = []
    if job.get("borrar_atascados"):
        for x in rows:
            if x.get("slug") and x.get("estado") in ("queued", "running") and x["slug"] not in owned \
                    and x["slug"] != "tennisbio-cola":
                d = kaggle(["borrar", "--slug", x["slug"]])
                gone.append(f"{x['slug']} ({d.returncode})")
    (logs / "kaggle_cuadernos.json").write_text(json.dumps({"cuadernos": rows, "borrados": gone}, ensure_ascii=False,
                                                           indent=1), encoding="utf-8")
    by: dict[str, int] = {}
    for x in rows:
        by[str(x.get("estado"))] = by.get(str(x.get("estado")), 0) + 1
    err = next((x["error"] for x in rows if x.get("error")), "")
    st = {"estado": "error" if err else "hecho", "accion": "inventario", "donde": "github",
          "fin": time.strftime("%Y-%m-%d %H:%M", time.gmtime(now)),
          "resultado": {"nota": (f"{len([x for x in rows if x.get('slug')])} cuadernos: "
                                 + ", ".join(f"{k} {v}" for k, v in sorted(by.items()) if k != "None")
                                 + (f"; borrados: {', '.join(gone)}" if gone else "") + (f"; error: {err}" if err else ""))}}
    state[job["id"]] = st
    return st


def compare_job(vol, job: dict, state: dict, logs: Path, now: float) -> dict:
    """T9 (#288, #289): job «comparar» — two runs of the same clip (`a`, `b`: queue jobs, by the folder recorded at
    their launch, or volume folders) compared with tennisbio.infra.equivalence; «hecho» when identical or equivalent,
    «revisar» otherwise (Claude looks at what differs: nothing that depends on it goes on). The whole comparison
    goes to nube-logs (cola/comparaciones/<id>.json)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
    from tennisbio.infra.equivalence import STROKE_FILES, compare, summary as eq_summary

    def folder(x):
        return str(x) if str(x).startswith("/") else (state.get(str(x)) or {}).get("salida")
    fa, fb = folder(job["a"]), folder(job["b"])
    st = {"estado": "error", "accion": "comparar", "donde": "github", "fin": time.strftime("%Y-%m-%d %H:%M", time.gmtime(now))}
    if not fa or not fb:
        st["resultado"] = {"nota": f"no se sabe dónde están las salidas de {job['a'] if not fa else job['b']}"}
    else:
        ma, mb = _read_json(vol, f"{fa}/manifest.json"), _read_json(vol, f"{fb}/manifest.json")
        if ma is None or mb is None:
            st["resultado"] = {"nota": f"sin manifest.json en {fa if ma is None else fb}"}
        else:
            sa = {f: v for f in STROKE_FILES if (v := _read_json(vol, f"{fa}/{f}")) is not None}
            sb = {f: v for f in STROKE_FILES if (v := _read_json(vol, f"{fb}/{f}")) is not None}
            res = compare(ma, mb, sa, sb)
            (logs / "comparaciones").mkdir(parents=True, exist_ok=True)
            unread = {p: e for p, e in READ_ERRORS.items() if p.startswith((fa, fb))}
            (logs / "comparaciones" / f"{job['id']}.json").write_text(
                json.dumps({"a": fa, "b": fb, **res, "no_leidos": unread, "experimento": bool(job.get("experimento"))},
                           ensure_ascii=False, indent=1), encoding="utf-8")
            st["estado"] = "hecho" if res["veredicto"] in SAME else "revisar"
            st["resultado"] = {"estado": st["estado"], "veredicto": res["veredicto"], "nota": eq_summary(res)[:600]}
    state[job["id"]] = st
    print(f"{job['id']}: {st['estado']} · {st['resultado'].get('nota', '')}")
    return st


def upload_state(vol, d: Path) -> bool:
    """T3: the queue's state also on the volume (/cola/), where the cloud's audit reads it («Cola de la nube», B7/B8)."""
    import almacen

    files = [d / f for f in QUEUE_FILES if (d / f).exists()]
    files += sorted((d / "comparaciones").glob("*.json"))              # T3: «Equivalencia entre infraestructuras»
    try:
        almacen.ModalStorage(vol, VOLUME).put_files(files, d, "/cola")
        return True
    except Exception as e:  # noqa: BLE001 — the next pass uploads it again; nube-logs has it meanwhile
        print(f"cola: estado al volumen ({type(e).__name__}: {e})")
        return False


if __name__ == "__main__":
    raise SystemExit(main())
