"""Paso 8 (14-11, #281-#283): the cloud's job queue (cloud/cola.py), its decisions without Modal."""
import json
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cloud"))

import cola  # noqa: E402
import nube  # noqa: E402

NOV = time.mktime((2026, 11, 14, 12, 0, 0, 0, 0, 0))
DEC = time.mktime((2026, 12, 1, 12, 0, 0, 0, 0, 0))
OFF = {"kaggle": {"ok": False, "motivo": "sin cuenta"}, "pc": {"ok": False, "motivo": "en pausa"}}


def _jobs():
    return [{"id": "prueba_gauff", "accion": "prueba", "partido": "gauff"},
            {"id": "gauff", "accion": "partido", "partido": "gauff", "tras": "prueba_gauff", "aprobado": True,
             "minutos_video": 150},
            {"id": "final", "accion": "partido", "partido": "final", "minutos_video": 210}]


def test_queue_file_and_workflow():
    q = yaml.safe_load((ROOT / "config" / "cola_nube.yaml").read_text(encoding="utf-8"))
    assert isinstance(q["trabajos"], list) and not cola.check_queue(q["trabajos"])
    assert q["gasto_modal_base"]["2026-11"] >= 28.05                 # the Usage page on 14-11
    wf = (ROOT / ".github" / "workflows" / "cola.yml").read_text(encoding="utf-8")
    assert "cron:" in wf and "python cloud/cola.py --cola config/cola_nube.yaml --logs logs" in wf
    assert "contents: write" in wf and "group: cola" in wf and "nube-logs" in wf
    # 14-11: GitHub did not run the schedule for hours: while any job is unfinished, each run starts the next one
    y = yaml.safe_load(wf)
    on = y.get("on") or y.get(True)
    assert {"schedule", "workflow_dispatch", "push", "workflow_run"} <= set(on) and on["workflow_run"]["workflows"] == ["Nube"]
    assert y["permissions"]["actions"] == "write"
    beat = y["jobs"]["latido"]
    last = beat["steps"][-1]
    assert last["name"] == "Siguiente vuelta" and last["if"] == "always()"
    assert "sleep 1500" in last["run"] and "gh workflow run cola.yml" in last["run"]
    assert beat["timeout-minutes"] > 25 + 2
    # 14-11 18:00: a push waited 25 min behind the sleeping heartbeat; now the pass has its own slot (never cancelled)
    # and only the newest heartbeat is kept
    assert "concurrency" not in y
    assert y["jobs"]["cola"]["concurrency"] == {"group": "cola", "cancel-in-progress": False}
    assert beat["concurrency"] == {"group": "cola-latido", "cancel-in-progress": True}
    assert beat["needs"] == "cola" and beat["if"].startswith("always()")
    assert y["jobs"]["cola"]["steps"][-1]["id"] == "cuenta" and "GITHUB_OUTPUT" in y["jobs"]["cola"]["steps"][-1]["run"]


def test_bad_jobs_are_named():
    bad = cola.check_queue([{"id": "a", "accion": "borrar"}, {"id": "b", "accion": "partido"},
                            {"id": "c", "accion": "prueba", "partido": "x", "tras": "z"}, {"id": "c", "accion": "informe"},
                            {"accion": "informe"}, {"id": "d e", "accion": "informe"}, {"id": "f", "accion": "informe",
                                                                                       "donde": "luna"}])
    text = " | ".join(bad)
    for part in ("a: acción", "b: falta el partido", "c: «tras» z", "c: id repetido", "sin id válido", "f: donde"):
        assert part in text, (part, bad)


def test_november_has_no_room_and_says_why():
    """14-11: 28.08 $ used of 30 (cap 29.5): a whole match (≈ 13.65 $) waits with its reason; the test before it fits
    (0.8 $); an unapproved match never goes; a job after an unfinished one waits for it."""
    spend = {}
    cola.set_base(spend, {"2026-11": 28.08})
    assert cola.modal_room(spend, NOV) == 1.42
    d = {i: (src, why) for i, src, why in cola.plan(_jobs(), {}, spend, OFF, NOV)}
    assert d["prueba_gauff"][0] == "modal"
    assert d["gauff"] == ("", "espera a prueba_gauff (pendiente)")
    assert d["final"] == ("", "falta la aprobación del usuario (#262)")
    state = {"prueba_gauff": {"estado": "hecho"}}
    d = {i: (src, why) for i, src, why in cola.plan(_jobs(), state, spend, OFF, NOV)}
    assert d["gauff"][0] == "" and "sin capacidad" in d["gauff"][1] and "Modal: quedan 1.42 $" in d["gauff"][1]
    assert "kaggle: sin cuenta" in d["gauff"][1] and "pc: en pausa" in d["gauff"][1]


def test_new_month_and_other_sources():
    """1-12: a new month starts with the whole credit; two jobs never count the same dollars; Kaggle, when it is
    connected, goes first; a job tied to a source waits for it."""
    spend = {}
    cola.set_base(spend, {"2026-11": 28.08})
    jobs = [{"id": "a", "accion": "partido", "partido": "a", "aprobado": True, "minutos_video": 210},
            {"id": "b", "accion": "partido", "partido": "b", "aprobado": True, "minutos_video": 210},
            {"id": "c", "accion": "partido", "partido": "c", "aprobado": True, "minutos_video": 210},
            {"id": "k", "accion": "informe", "donde": "pc"}]
    d = {i: (src, why) for i, src, why in cola.plan(jobs, {}, spend, OFF, DEC)}
    assert d["a"][0] == d["b"][0] == "modal"                         # 2 × 13.65 $ fit in 29.5 $
    assert d["c"][0] == "" and "sin capacidad" in d["c"][1]          # the third does not
    assert d["k"] == ("", "sin capacidad: pc: en pausa")
    on = {"kaggle": {"ok": True, "motivo": "quedan 25 h esta semana"}, "pc": {"ok": False}}
    assert cola.plan(jobs[:1], {}, spend, on, DEC)[0][1] == "kaggle"


def test_launch_and_result_keep_the_spend():
    spend, state = {}, {}
    cola.set_base(spend, {"2026-12": 0.0})
    job = {"id": "prueba_x", "accion": "prueba", "partido": "x"}
    cola.record_launch(state, spend, job, "modal", "fc-01ABC", DEC)
    assert state["prueba_x"]["estado"] == "en_marcha"
    assert state["prueba_x"]["ruta"] == "/runs/partido__prueba_x/estado.json"
    assert cola.modal_room(spend, DEC) == round(cola.CAP_USD - 0.8, 2)
    assert cola.plan([job], state, spend, OFF, DEC) == []            # running: not launched again
    cola.record_result(state, spend, "prueba_x", {"estado": "hecho", "coste_usd": 0.42, "segundos": 1400}, DEC)
    assert state["prueba_x"]["estado"] == "hecho" and state["prueba_x"]["resultado"]["coste_usd"] == 0.42
    assert cola.modal_room(spend, DEC) == round(cola.CAP_USD - 0.42, 2)  # the real cost replaces the estimate
    cola.record_launch(state, spend, {"id": "y", "accion": "informe"}, "modal", "fc-2", DEC)
    cola.record_result(state, spend, "y", {"estado": "error", "nota": "falló"}, DEC)
    assert state["y"]["estado"] == "error"
    assert cola.run_path({"id": "z", "accion": "partido", "partido": "p"}) == "/runs/partido_p/estado.json"
    assert cola.run_path({"id": "inf3", "accion": "informe"}) == "/runs/inf3/estado.json"


def test_dry_pass_writes_the_state_without_modal(tmp_path, monkeypatch):
    q = tmp_path / "cola.yaml"
    q.write_text(yaml.safe_dump({"gasto_modal_base": {"2026-11": 28.08}, "trabajos": _jobs() + [{"id": "mal", "accion": "x"}]}),
                 encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    assert cola.main(["--cola", str(q), "--logs", str(tmp_path / "logs"), "--en-seco"]) == 0
    d = tmp_path / "logs" / "cola"
    md = (d / "estado.md").read_text(encoding="utf-8")
    assert "| gauff | partido | gauff | pendiente |" in md and "espera a prueba_gauff" in md and "mal" not in md
    assert cola._sources(tmp_path)["pc"]["ok"] is False                                 # #284: the PC is never used
    assert json.loads((d / "estado.json").read_text(encoding="utf-8")) == {}       # dry: nothing launched
    assert json.loads((d / "gasto.json").read_text(encoding="utf-8"))["modal"]["2026-11"]["base_usd"] == 28.08


def test_kaggle_takes_one_job_at_a_time_within_its_weekly_hours(monkeypatch):
    spend = {}
    cola.set_base(spend, {"2026-11": 28.08})
    on = {"kaggle": {"ok": True, "motivo": ""}, "pc": {"ok": False, "motivo": "no se usa"}}
    jobs = [{"id": "a", "accion": "partido", "partido": "a", "aprobado": True, "minutos_video": 150},
            {"id": "b", "accion": "prueba", "partido": "b"},
            {"id": "inf", "accion": "informe"}]
    d = {i: (src, why) for i, src, why in cola.plan(jobs, {}, spend, on, NOV)}
    need = round(cola.KAGGLE_H_PER_VIDEO_MIN * 150, 2)                 # 12.75 h with the measured rate (v19)
    assert d["a"][0] == "kaggle" and f"previstas {need:.1f} h" in d["a"][1]
    assert d["b"][0] == "modal"                               # Kaggle is busy with «a»: the test goes to Modal
    assert d["inf"][0] == "modal"                             # the report never goes to Kaggle
    cola.record_launch(st := {}, spend, jobs[0], "kaggle", "kaggle", NOV)
    assert st["a"]["intentos"] == 1 and cola.kaggle_room(spend, NOV) == round(cola.KAGGLE_CAP_H - need, 2)
    cola.record_launch(st, spend, jobs[0], "kaggle", "kaggle", NOV + 700)        # launched again
    assert st["a"]["intentos"] == 2 and cola.kaggle_room(spend, NOV) == round(cola.KAGGLE_CAP_H - need, 2)
    cola.record_result(st, spend, "a", {"estado": "hecho", "horas_kaggle": 4.2, "coste_usd": 0.0}, NOV + 9000)
    assert cola.kaggle_room(spend, NOV) == round(cola.KAGGLE_CAP_H - 4.2, 2)
    assert cola.modal_room(spend, NOV) == round(29.5 - 28.08, 2)          # a Kaggle job never counts as Modal spend
    full = {"kaggle": {"trabajos": {"x": {"horas": 27.0}}}}
    spend2 = {"kaggle": {cola.week(NOV): full["kaggle"]}}
    cola.set_base(spend2, {"2026-11": 28.08})
    d = {i: (src, why) for i, src, why in cola.plan(jobs[:1], {}, spend2, on, NOV)}
    assert d["a"][0] == "" and "kaggle: quedan 1.0 h esta semana" in d["a"][1]


def test_a_stuck_or_cut_kaggle_session_is_launched_again_then_given_up():
    st = {"lanzado_ts": NOV, "intentos": 1}
    assert cola.kaggle_step(st, "running", None, NOV + 5000) == ("nada", "")
    assert cola.kaggle_step(st, "queued", None, NOV + 300) == ("nada", "")
    assert cola.kaggle_step(st, "queued", None, NOV + 1800) == ("nada", "")      # 14-11: its GPUs busy: it waits
    act, why = cola.kaggle_step(st, "queued", None, NOV + cola.KAGGLE_QUEUE_MAX_S + 1)
    assert act == "relanzar" and f"en cola de Kaggle más de {cola.KAGGLE_QUEUE_MAX_S // 60} min" in why
    assert cola.kaggle_step(st, "error", None, NOV + 60)[0] == "relanzar"
    assert cola.kaggle_step(st, "desconocido", None, NOV + 300) == ("nada", "")
    assert cola.kaggle_step(st, "desconocido", None, NOV + 601)[0] == "relanzar"      # refused launch, nothing behind
    assert cola.kaggle_step(st, "complete", {"estado": "en curso"}, NOV + 43000)[0] == "relanzar"
    assert cola.kaggle_step(st, "complete", {"estado": "hecho"}, NOV + 43000) == ("recoger", "")
    assert cola.kaggle_step(st, "error", {"estado": "error"}, NOV + 60) == ("recoger", "")
    act, why = cola.kaggle_step({"lanzado_ts": NOV, "intentos": cola.KAGGLE_TRIES}, "queued", None,
                                NOV + cola.KAGGLE_QUEUE_MAX_S + 1)
    assert act == "error" and f"({cola.KAGGLE_TRIES} intentos)" in why


def test_a_running_session_whose_machine_does_nothing_is_ended_once():
    """22-11 (actualizar_zheng_b): its analysis ended at 19:32, its runner stopped reading at 19:01 and the session
    stayed «running» with the machine idle (CPU 1 %, GPU 0 %) until cancelled by hand at 20:42. Idle for longer than
    KAGGLE_IDLE_MAX_S (its runner's «inactiva_desde»): its notebook is deleted and it is launched again, once."""
    st = {"lanzado_ts": NOV, "intentos": 1}
    idle = {"estado": "en curso", "inactiva_desde": NOV + 3600}
    assert cola.kaggle_step(st, "running", idle, NOV + 3600 + cola.KAGGLE_IDLE_MAX_S - 60) == ("nada", "")
    assert cola.kaggle_step(st, "running", {"estado": "en curso"}, NOV + 40000) == ("nada", "")   # working: goes on
    act, why = cola.kaggle_step(st, "running", idle, NOV + 3600 + cola.KAGGLE_IDLE_MAX_S + 60)
    assert act == "relanzar" and why.startswith(cola.IDLE_TAG) and "46 min" in why
    act, why = cola.kaggle_step({**st, "parada": True}, "running", idle, NOV + 3600 + cola.KAGGLE_IDLE_MAX_S + 60)
    assert act == "error" and "otra vez" in why
    assert cola.kaggle_step(st, "running", {**idle, "estado": "hecho"}, NOV + 90000) == ("recoger", "")
    src = (ROOT / "cloud" / "cola.py").read_text(encoding="utf-8")
    assert 'if kst in ("queued", "running"):' in src           # the idle session is deleted, not left to its 12 h
    assert 'state[jid]["parada"] = True' in src


def test_kaggle_source_needs_its_keys_its_switch_and_a_free_notebook(monkeypatch):
    monkeypatch.delenv("KAGGLE_API_TOKEN", raising=False)
    assert "sin sus claves" in cola._sources(ROOT)["kaggle"]["motivo"]
    monkeypatch.setenv("KAGGLE_API_TOKEN", "x")
    monkeypatch.setenv("KAGGLE_USERNAME", "u")
    assert "aún no activado" in cola._sources(ROOT, {"kaggle_activo": False})["kaggle"]["motivo"]
    assert cola._sources(ROOT, {"kaggle_activo": True})["kaggle"]["ok"] is True
    busy = {"g": {"estado": "en_marcha", "donde": "kaggle"}}
    assert cola._sources(ROOT, {"kaggle_activo": True}, busy)["kaggle"] == {"ok": True, "motivo": "", "libres": 1}  # T20
    busy["h"] = {"estado": "en_marcha", "donde": "kaggle"}
    assert cola._sources(ROOT, {"kaggle_activo": True}, busy)["kaggle"] == {"ok": False, "motivo": "ocupado con g, h"}
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "cola.yml").read_text(encoding="utf-8"))
    job = wf["jobs"]["cola"]
    assert job["env"]["KAGGLE_API_TOKEN"] == "${{ secrets.KAGGLE_API_TOKEN }}"
    assert "sleep 300" in wf["jobs"]["latido"]["steps"][-1]["run"]                   # every 5 min while running
    q = yaml.safe_load((ROOT / "config" / "cola_nube.yaml").read_text(encoding="utf-8"))
    assert "kaggle_activo" in q


def test_a_test_with_a_serious_fault_is_not_passed_and_keeps_its_match_waiting():
    """R40 (14-11): Gauff's 10-minute test ended «hecho» with 0 scoreboard readings (C1): the match after it would have
    started with a known fault (#247). Now such a test is «revisar» and its match waits."""
    spend, state = {}, {}
    cola.set_base(spend, {"2026-12": 0.0})
    t = {"id": "t", "accion": "prueba", "partido": "g"}
    m = {"id": "m", "accion": "partido", "partido": "g", "tras": "t", "aprobado": True}
    cola.record_launch(state, spend, t, "kaggle", "kaggle", DEC)
    assert state["t"]["ruta"] == "/runs/kaggle_t/estado.json"            # its own folder, never over Modal's test
    cola.record_result(state, spend, "t", {"estado": "hecho", "fallos": {"score": {"entrada.cobertura_baja": {
        "nivel": "C1", "n": 1}}}}, DEC)
    assert state["t"]["estado"] == "revisar" and "score: entrada.cobertura_baja (C1)" in state["t"]["resultado"]["nota"]
    d = {i: (src, why) for i, src, why in cola.plan([t, m], state, spend, OFF, DEC)}
    assert "t" not in d and d["m"] == ("", "espera a t (revisar)")
    cola.record_launch(state, spend, t, "modal", "fc", DEC)
    cola.record_result(state, spend, "t", {"estado": "hecho", "fallos": {"court": {"x": {"nivel": "C2"}}}}, DEC)
    assert state["t"]["estado"] == "hecho"                                  # a C2 within budget does not stop it
    assert cola.run_path(t) == "/runs/partido__prueba_g/estado.json"


def test_an_older_runs_state_is_not_taken_for_this_launch():
    """Bringing a match up to date writes in the folder of its first analysis, whose estado.json says «hecho»: only a
    state started after this launch counts."""
    launched = {"lanzado_ts": DEC}
    old = {"estado": "hecho", "inicio": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(NOV))}
    new = {"estado": "en curso", "inicio": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(DEC + 60))}
    assert not cola.fresh(old, launched) and cola.fresh(new, launched)
    assert cola.fresh({"estado": "hecho"}, launched) and not cola.fresh(None, launched)
    assert cola.fresh(old, {})                                        # launched before this check: as before


def test_whole_matches_can_wait_and_a_job_can_start_again():
    """14-11 (#287): whole matches wait for the cloud-native phase B (`partidos_en_espera`); the final launched on Kaggle
    (left queued) starts again once (`reiniciar: ["final#1"]`), never a job already done."""
    spend, state = {}, {}
    cola.set_base(spend, {"2026-12": 0.0})
    on = {"kaggle": {"ok": True, "motivo": ""}, "pc": {"ok": False}}
    jobs = [{"id": "final", "accion": "partido", "partido": "f", "aprobado": True},
            {"id": "t", "accion": "prueba", "partido": "g", "donde": "kaggle"}]
    cola.record_launch(state, spend, jobs[0], "kaggle", "kaggle", DEC)
    state["hecho"] = {"estado": "hecho"}
    done = []
    assert cola.restart(state, spend, ["final#1", "hecho#1"], done) == ["final#1"]
    assert "final" not in state and "final" not in spend["kaggle"][cola.week(DEC)]["trabajos"] and "hecho" in state
    assert cola.restart(state, spend, ["final#1"], ["final#1"]) == []            # once per token
    d = {i: (src, why) for i, src, why in cola.plan(jobs, state, spend, on, DEC, "después de la fase B")}
    assert d["final"] == ("", "después de la fase B") and d["t"][0] == "kaggle"


def test_a_match_test_waits_with_its_match():
    """15-11 (#295): the queue launched Sinner's 10-min test while its match waited for the cloud-native phase; a
    match's test checks the code the match will run with, so it waits too. Tests of no match (experiments) do not."""
    on = {"kaggle": {"ok": True, "motivo": "", "libres": 2}, "pc": {"ok": False}}
    jobs = [{"id": "prueba_s", "accion": "prueba", "partido": "s", "donde": "kaggle"},
            {"id": "s", "accion": "partido", "partido": "s", "tras": "prueba_s", "aprobado": True},
            {"id": "prueba_x", "accion": "prueba", "partido": "g", "donde": "kaggle"}]
    d = {i: (src, why) for i, src, why in cola.plan(jobs, {}, {}, on, DEC, "hasta la nube nativa")}
    assert d["prueba_s"] == ("", "hasta la nube nativa") and d["prueba_x"][0] == "kaggle"
    d = {i: (src, why) for i, src, why in cola.plan(jobs, {}, {}, on, DEC)}
    assert d["prueba_s"][0] == "kaggle"                                   # nothing held: as before


def test_a_refused_kaggle_push_is_not_a_launch():
    """14-11: Kaggle refused every push for two hours («Maximum batch GPU session count of 2 reached») with exit code 0,
    and the queue counted them as launches."""
    assert cola.push_refused("Kernel push error: Maximum batch GPU session count of 2 reached.\n") \
        == "Kernel push error: Maximum batch GPU session count of 2 reached."
    assert cola.push_refused("Kernel version 9 successfully pushed.  Please check progress at ...") == ""


def test_a_proof_of_concept_goes_to_kaggle_only():
    jobs = [{"id": "medir_raqueta_trt", "accion": "medir", "prueba": "raqueta", "donde": "kaggle"}]
    assert cola.check_queue(jobs) == [] and cola.check_queue([{"id": "m", "accion": "medir"}]) != []
    on = {"kaggle": {"ok": True, "motivo": ""}, "pc": {"ok": False}}
    assert cola.plan(jobs, {}, {}, on, DEC)[0][1] == "kaggle"
    assert cola.run_path(jobs[0], "kaggle") == "/runs/kaggle_medir_raqueta_trt/estado.json"
    any_src = [{"id": "m2", "accion": "medir", "prueba": "raqueta"}]
    d = cola.plan(any_src, {}, {}, OFF, DEC)[0]
    assert d[1] == "" and "Modal: las pruebas de concepto van en Kaggle" in d[2]


def test_the_queue_state_goes_to_the_volume_for_the_audit(tmp_path):
    """T3 (14-11): the cloud's audit («Cola de la nube», B7/B8) reads the queue's state on the volume (/cola/)."""
    class Batch:
        def __init__(self):
            self.put = []

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def put_file(self, src, dst):
            self.put.append(dst)

    class Vol:
        b = Batch()

        def batch_upload(self, force=False):
            assert force
            return self.b

    for f in ("estado.json", "vuelta.json"):
        (tmp_path / f).write_text("{}", encoding="utf-8")
    v = Vol()
    assert cola.upload_state(v, tmp_path) and v.b.put == ["/cola/estado.json", "/cola/vuelta.json"]

    class Broken:
        def batch_upload(self, force=False):
            raise RuntimeError("sin red")
    assert cola.upload_state(Broken(), tmp_path) is False           # said, never the pass
    state = {}
    cola.record_launch(state, {}, {"id": "g", "accion": "partido", "partido": "m"}, "kaggle", "kaggle", 0.0)
    assert state["g"]["partido"] == "m"


def test_two_kaggle_sessions_at_once():
    """T20 (14-11): Kaggle's two GPU sessions used at once (one notebook per job); a third job waits."""
    jobs = [{"id": f"m{i}", "accion": "medir", "prueba": "raqueta", "donde": "kaggle"} for i in range(3)]
    src = {"kaggle": {"ok": True, "motivo": "", "libres": 2}}
    got = cola.plan(jobs, {}, {}, src, 0.0)
    assert [g[1] for g in got] == ["kaggle", "kaggle", ""] and "sesiones ocupadas" in got[2][2]
    got = cola.plan(jobs, {}, {}, {"kaggle": {"ok": True, "motivo": "", "libres": 1}}, 0.0)
    assert [g[1] for g in got] == ["kaggle", "", ""]


def test_compare_jobs_wait_and_run_here(tmp_path):
    """T9: «comparar» waits for both runs, then the queue itself compares them (no GPU) and records the verdict."""
    assert cola.TEST_PREFIX == nube.TEST_PREFIX
    j = {"id": "c", "accion": "comparar", "a": "/kaggle_pruebas/output/_prueba_m", "b": "p2"}
    assert not cola.check_queue([j, {"id": "p2", "accion": "prueba", "partido": "m"}])
    assert "comparar necesita" in cola.check_queue([{"id": "c", "accion": "comparar", "a": "x"}])[0]
    assert cola.plan([j], {}, {}, {}, 0.0) == [("c", "", "espera a p2")]
    state = {"p2": {"estado": "hecho"}}
    assert cola.plan([j], state, {}, {}, 0.0)[0][1] == "github"
    # where a Kaggle test leaves its outputs (each its own folder), recorded at its launch
    p2 = {"id": "p2", "accion": "prueba", "partido": "m"}
    assert cola.output_of(p2, "kaggle") == "/kaggle_pruebas/p2/output/_prueba_m"
    assert cola.output_of({"id": "g", "accion": "partido", "partido": "m"}, "kaggle") == "/output/m"
    st = {}
    cola.record_launch(st, {}, p2, "kaggle", "kaggle", 0.0)
    assert st["p2"]["salida"] == "/kaggle_pruebas/p2/output/_prueba_m"
    state["p2"]["salida"] = st["p2"]["salida"]
    man = json.dumps({"fine": {"out_hash": "h"}}).encode()
    strokes = json.dumps([{"t": 1.0, "stroke": "forehand", "m": {"x": 1.0}}]).encode()
    files = {"kaggle_pruebas/output/_prueba_m/manifest.json": man, "kaggle_pruebas/p2/output/_prueba_m/manifest.json": man,
             "kaggle_pruebas/output/_prueba_m/strokes.json": strokes,
             "kaggle_pruebas/p2/output/_prueba_m/strokes.json": strokes}

    class Vol:
        def read_file(self, path):
            if path not in files:
                raise FileNotFoundError(path)
            return [files[path]]
    r = cola.compare_job(Vol(), j, state, tmp_path, 0.0)
    assert r["estado"] == "hecho" and r["resultado"]["veredicto"] == "idéntica"
    assert json.loads((tmp_path / "comparaciones" / "c.json").read_text(encoding="utf-8"))["veredicto"] == "idéntica"
    files["kaggle_pruebas/p2/output/_prueba_m/strokes.json"] = json.dumps([]).encode()
    files["kaggle_pruebas/p2/output/_prueba_m/manifest.json"] = json.dumps({"fine": {"out_hash": "z"}}).encode()
    assert cola.compare_job(Vol(), j, state, tmp_path, 0.0)["estado"] == "revisar"     # Claude looks, nothing goes on
    assert cola.compare_job(Vol(), {**j, "b": "nadie"}, state, tmp_path, 0.0)["estado"] == "error"


def test_a_test_with_other_settings(monkeypatch):
    """T5: a test job may carry «config» (the settings a proof of concept tries on the whole clip): Kaggle only."""
    j = {"id": "p", "accion": "prueba", "partido": "m", "config": {"hwaccel": "cuda"}}
    assert not cola.check_queue([j])
    assert "solo vale para una prueba" in cola.check_queue([{**j, "accion": "partido"}])[0]
    assert "es un diccionario" in cola.check_queue([{**j, "config": "hwaccel=cuda"}])[0]
    got = cola.plan([{**j, "donde": "modal"}], {}, {"modal": {}}, {}, NOV)
    assert got[0][1] == "" and "Kaggle" in got[0][2]
    calls = []

    class R:
        returncode, stdout, stderr = 0, "ok", ""
    monkeypatch.setattr(cola, "_kaggle", lambda args: calls.append(args) or R())
    assert cola.kaggle_launch(j)
    launch = calls[-1]
    assert launch[launch.index("--config") + 1] == '{"hwaccel": "cuda"}'


def test_a_free_kaggle_session_with_quota_left_wakes_claude(monkeypatch):
    """21-11 (the user: «¿por qué has estado parado y no has encolado trabajos?»): the GPU sessions stood idle 1 h 40 min
    with 26 h left. A free session with quota left is said in the mailbox, again every 2 h while it stays so; not when
    both are busy (and then the next free one is said at once), nor with little quota, nor with the queue paused."""
    monkeypatch.setattr(cola, "kaggle_room", lambda spend, now, state=None: 26.2)
    free = {"kaggle": {"ok": True, "motivo": "", "libres": 2}}
    spend = {}
    line = cola.idle_notice({}, spend, free, NOV)
    assert "2 de 2 sesiones de GPU libres" in line and "26.2 h" in line and spend["aviso_ocioso_ts"] == NOV
    assert cola.idle_notice({}, spend, free, NOV + 3600) == ""                    # said an hour ago
    assert cola.idle_notice({}, spend, free, NOV + 2 * 3600 + 1) == ""            # 05-12: said once per free stretch
    busy = {"kaggle": {"ok": False, "motivo": "ocupado con a, b"}}
    assert cola.idle_notice({}, spend, busy, NOV + 2 * 3600 + 60) == "" and "aviso_ocioso_ts" not in spend
    assert cola.idle_notice({}, spend, {"kaggle": {"ok": True, "libres": 1}}, NOV + 2 * 3600 + 120).startswith(
        "Kaggle: 1 de 2")
    assert cola.idle_notice({}, {}, free, NOV, paused=True) == ""
    chain = [{"id": "t_a", "donde": "kaggle", "cpu": True}, {"id": "t_b", "donde": "kaggle", "tras": "t_a"}]
    running_a = {"t_a": {"estado": "en_marcha", "donde": "kaggle", "cpu": True}}
    assert cola.idle_notice(running_a, {}, free, NOV, jobs=chain) == ""          # t_b is about to take it
    assert cola.idle_notice({"t_a": {"estado": "hecho"}, "t_b": {"estado": "hecho"}}, {}, free, NOV, jobs=chain) != ""
    monkeypatch.setattr(cola, "kaggle_room", lambda spend, now, state=None: 0.5)
    assert cola.idle_notice({}, {}, free, NOV) == ""                              # the week is spent
    src = (ROOT / "cloud" / "cola.py").read_text(encoding="utf-8")
    assert "events(before, state) + ([idle] if idle else [])" in src


def test_what_wakes_claude(tmp_path):
    """#291 (14-11): only what needs Claude wakes him (no polling): a job that has just finished, failed or stopped in
    «revisar», or a new Kaggle refusal; a pass where nothing changed posts nothing."""
    before = {"a": {"estado": "en_marcha"}, "b": {"estado": "hecho"}, "c": {}}
    after = {"a": {"estado": "hecho", "resultado": {"nota": "idéntica"}}, "b": {"estado": "hecho"},
             "c": {"aviso": "Kaggle no lo aceptó: Maximum batch GPU session count"}, "d": {"estado": "en_marcha"}}
    ev = cola.events(before, after)
    assert ev == ["`a` → **hecho**: idéntica", "`c` → aviso: Kaggle no lo aceptó: Maximum batch GPU session count"]
    assert cola.events(after, after) == [] and cola.wake_message([], NOV) == ""
    msg = cola.wake_message(ev, NOV)
    assert "2 cambio(s)" in msg and "- `a` → **hecho**" in msg
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "cola.yml").read_text(encoding="utf-8"))
    steps = {s.get("name"): s for s in wf["jobs"]["cola"]["steps"]}
    assert "--avisos avisos.md" in steps["Una vuelta de la cola"]["run"]
    assert "gh pr comment" in steps["Avisar a Claude"]["run"] and wf["permissions"]["pull-requests"] == "write"
    # the dry run writes the (empty) message too
    q = tmp_path / "q.yaml"
    q.write_text("trabajos: []\n", encoding="utf-8")
    assert cola.main(["--cola", str(q), "--logs", str(tmp_path / "logs"), "--en-seco", "--avisos", str(tmp_path / "a.md")]) == 0
    assert (tmp_path / "a.md").read_text(encoding="utf-8") == ""


def test_relaunch_gets_a_new_notebook_and_poc_results_reach_the_logs(tmp_path):
    """R45 (14-11): a relaunch after a stuck queue gets a new notebook name; every finished proof of concept's result
    is copied to nube-logs (cola/pruebas/<id>.json), the finished ones too, once."""
    assert cola.notebook_slug("medir_raqueta_trt") == "tennisbio-medir-raqueta-trt"
    assert cola.notebook_slug("medir_raqueta_trt", 4) == "tennisbio-medir-raqueta-trt-4"
    files = {"runs/kaggle_medir_video_nvdec/estado.json": json.dumps(
        {"estado": "hecho", "poc": {"opciones": {"cpu": {"ms_por_fotograma": 9.0}}}}).encode()}

    class Vol:
        def read_file(self, path):
            if path not in files:
                raise FileNotFoundError(path)
            return [files[path]]
    state = {"medir_video_nvdec": {"accion": "medir", "estado": "hecho", "ruta": "/runs/kaggle_medir_video_nvdec/estado.json"},
             "medir_x": {"accion": "medir", "estado": "en_marcha", "ruta": "/runs/x/estado.json"},
             "p": {"accion": "prueba", "estado": "hecho", "ruta": "/runs/p/estado.json"}}
    files["runs/p/estado.json"] = json.dumps({"estado": "hecho", "etapas": {"fine": 1800}, "secreto": "x"}).encode()
    assert cola.copy_poc_results(Vol(), state, tmp_path) == ["medir_video_nvdec", "p"]
    run = json.loads((tmp_path / "ejecuciones" / "p.json").read_text(encoding="utf-8"))
    assert run["etapas"] == {"fine": 1800} and "secreto" not in run
    got = json.loads((tmp_path / "pruebas" / "medir_video_nvdec.json").read_text(encoding="utf-8"))
    assert got["poc"]["opciones"]["cpu"]["ms_por_fotograma"] == 9.0
    assert cola.copy_poc_results(Vol(), state, tmp_path) == []                         # once


def test_the_measures_job_verdict_per_match_reaches_the_logs_also_when_copied_before(tmp_path):
    """06-12 (#44): the measures job writes per match whether it came from the cache; that verdict reaches nube-logs,
    and a copy made before it was kept is made once more (only once)."""
    files = {"runs/medidas_sondeo/estado.json": json.dumps(
        {"estado": "hecho", "resultado": {"m1": {"veredicto": "desde la caché", "clips": 40}}, "secreto": 1}).encode()}
    reads = []

    class Vol:
        def read_file(self, path):
            reads.append(path)
            if path not in files:
                raise FileNotFoundError(path)
            return [files[path]]
    state = {"medidas_sondeo": {"accion": "medir", "estado": "hecho", "ruta": "/runs/medidas_sondeo/estado.json"}}
    old = tmp_path / "pruebas" / "medidas_sondeo.json"
    old.parent.mkdir(parents=True)
    old.write_text(json.dumps({"estado": "hecho", "poc": None}), encoding="utf-8")       # copied before
    assert cola.copy_poc_results(Vol(), state, tmp_path) == ["medidas_sondeo"]
    got = json.loads(old.read_text(encoding="utf-8"))
    assert got["resultado"]["m1"]["veredicto"] == "desde la caché" and "secreto" not in got
    n = len(reads)
    assert cola.copy_poc_results(Vol(), state, tmp_path) == [] and len(reads) == n      # once


def test_a_queued_session_keeps_its_place_for_hours():
    """R46 (14-11): «queued» means Kaggle accepted the session and waits for a free GPU; relaunching it early only
    sends it to the back of Kaggle's queue."""
    assert cola.KAGGLE_QUEUE_MAX_S >= 3 * 3600
    assert cola.kaggle_step({"lanzado_ts": NOV, "intentos": 1}, "queued", None, NOV + 2 * 3600) == ("nada", "")


def test_cancel_frees_a_kaggle_session_and_start_is_noted():
    """R46 (14-11): a job cancelled by the configuration frees its Kaggle session (its notebook deleted) and ends with
    the reason; when Kaggle first runs a session, the wait in its queue is noted."""
    deleted = []
    state = {"r": {"estado": "en_marcha", "donde": "kaggle", "cuaderno": "tennisbio-r-4"},
             "p": {}, "h": {"estado": "hecho"}}
    got = cola.cancel(state, ["r", "p", "h"], {"r": "GPU al 9 %", "p": "x", "h": "y"}, deleted.append)
    assert got == ["r", "p"] and deleted == ["tennisbio-r-4"]
    assert state["r"]["estado"] == "error" and state["r"]["resultado"]["nota"] == "cancelado: GPU al 9 %"
    assert state["h"]["estado"] == "hecho"
    st = {"lanzado_ts": NOV}
    cola.note_start(st, "queued", NOV + 600)
    assert "arranco" not in st
    cola.note_start(st, "running", NOV + 2400)
    assert st["espera_min"] == 40 and st["arranco"]
    cola.note_start(st, "running", NOV + 9000)
    assert st["espera_min"] == 40                                                      # the first time only


def test_a_cancelled_kaggle_job_counts_the_hours_it_ran():
    """14-11: a cancelled job's week counts the hours it really ran, not its estimate (11 h for Gauff would have held
    the quota)."""
    spend = {"kaggle": {cola.week(NOV): {"trabajos": {"g": {"estimado_h": 11.3}}}}}
    state = {"g": {"estado": "en_marcha", "donde": "kaggle", "lanzado_ts": NOV, "arranco": "2026-11-14 22:30"},
             "q": {"estado": "en_marcha", "donde": "kaggle", "lanzado_ts": NOV}}
    spend["kaggle"][cola.week(NOV)]["trabajos"]["q"] = {"estimado_h": 1.0}
    cola.cancel(state, ["g", "q"], {"g": "R48", "q": "x"}, lambda slug: None, spend, NOV + 4680)
    assert spend["kaggle"][cola.week(NOV)]["trabajos"]["g"]["horas"] == 1.3
    assert spend["kaggle"][cola.week(NOV)]["trabajos"]["q"]["horas"] == 0.0              # never started: nothing
    del spend["kaggle"][cola.week(NOV)]["trabajos"]["q"]
    assert cola.kaggle_room(spend, NOV) == round(cola.KAGGLE_CAP_H - 1.3, 2)


def test_kaggle_room_from_its_own_counter():
    """R49 (15-11): the ledger had kept estimates of jobs that never ran (1.4 h left when Kaggle had ~24); with
    Kaggle's own counter read this pass, the room is what Kaggle says minus what the running jobs may still take."""
    spend = {"kaggle": {cola.week(NOV): {"trabajos": {"v16": {"estimado_h": 1.0}, "final": {"estimado_h": 8.0},
                                                       "p": {"estimado_h": 1.0}}}},
             "kaggle_real": {"usadas_h": 6.0, "total_h": 30.0, "renueva": "2026-11-21 00:00", "ts": NOV}}
    state = {"final": {"estado": "en_marcha", "donde": "kaggle", "lanzado_ts": NOV - 3600, "arranco": "x"},
             "p": {"estado": "en_marcha", "donde": "kaggle", "lanzado_ts": NOV}, "v16": {"estado": "error"}}
    assert cola.kaggle_room(spend, NOV, state) == round(28.0 - 6.0 - (8.0 - 1.0) - 1.0, 2)      # 14.0
    old = {**spend, "kaggle_real": {**spend["kaggle_real"], "ts": NOV - 7200}}                    # stale: the ledger
    assert cola.kaggle_room(old, NOV, state) == round(28.0 - 10.0, 2)
    st = {"x": {"estado": "en_marcha", "donde": "kaggle", "lanzado_ts": NOV}}
    sp = {"kaggle": {cola.week(NOV): {"trabajos": {"x": {"estimado_h": 1.0}}}}}
    cola.record_result(st, sp, "x", {"estado": "error", "nota": "nunca arrancó"}, NOV + 9000)
    assert sp["kaggle"][cola.week(NOV)]["trabajos"]["x"]["horas"] == 0.0                         # never ran


def test_running_reservations_follow_the_measured_rate():
    """R49: a running job's reservation is re-estimated with the current rate each pass."""
    job = {"id": "final", "accion": "partido", "partido": "f", "aprobado": True}
    spend = {"kaggle": {cola.week(NOV): {"trabajos": {"final": {"estimado_h": 17.85}, "x": {"estimado_h": 1.0}}}}}
    state = {"final": {"estado": "en_marcha", "donde": "kaggle"}, "x": {"estado": "hecho"}}
    cola.refresh_estimates(state, spend, {"final": job})
    t = spend["kaggle"][cola.week(NOV)]["trabajos"]
    assert t["final"]["estimado_h"] == cola.estimate_h(job) < 17.85 and t["x"]["estimado_h"] == 1.0


def test_a_reports_audit_reaches_the_logs(tmp_path):
    """15-11 (#297): a finished report's audit (and its page when small) is copied to nube-logs/cola/informes/<id>."""
    files = {"runs/informe_beta/auditoria.md": b"# Auditoria", "runs/informe_beta/auditoria.json": b"{}",
             "runs/informe_beta/informe.html": b"<html></html>"}

    class Vol:
        def read_file(self, path):
            if path not in files:
                raise FileNotFoundError(path)
            return [files[path]]
    state = {"informe_beta": {"accion": "informe", "estado": "hecho", "ruta": "/runs/informe_beta/estado.json"}}
    assert cola.copy_poc_results(Vol(), state, tmp_path) == ["informe_beta"]
    d = tmp_path / "informes" / "informe_beta"
    assert (d / "auditoria.md").read_bytes() == b"# Auditoria"
    assert not (d / "informe.html").exists()            # 15-11: the page stays on the private volume
    assert cola.copy_poc_results(Vol(), state, tmp_path) == []


def test_experiments_are_not_equivalence_checks(tmp_path):
    """R51 (15-11): quality and model experiments compare different settings on purpose; their comparisons say so and
    the audit's equivalence check skips them."""
    d = tmp_path / "comparaciones"
    d.mkdir()
    (d / "x.json").write_text(json.dumps({"veredicto": "distinta"}), encoding="utf-8")
    assert cola.mark_experiments(tmp_path, ["x", "nada"]) == ["x"]
    assert json.loads((d / "x.json").read_text(encoding="utf-8"))["experimento"] is True
    assert cola.mark_experiments(tmp_path, ["x"]) == []
    from tennisbio.audit import equivalence_item
    root = tmp_path / "vol"
    (root / "cola" / "comparaciones").mkdir(parents=True)
    (root / "cola" / "comparaciones" / "e.json").write_text(json.dumps(
        {"veredicto": "distinta", "ficheros_de_un_solo_lado": [], "experimento": True}), encoding="utf-8")
    (root / "cola" / "comparaciones" / "q.json").write_text(json.dumps(
        {"veredicto": "idéntica", "ficheros_de_un_solo_lado": []}), encoding="utf-8")
    assert equivalence_item(root)["status"] == "ok"


def test_a_reading_copies_small_volume_files_to_the_logs(tmp_path):
    """R52 (15-11): Zheng's fine-pass errors live on the volume; «leer» copies small text files to nube-logs in the
    queue's own pass (no GPU, no Modal credit)."""
    files = {"output/z/strokes_errores.json": b'[{"t": 1}]'}

    class Vol:
        def read_file(self, path):
            if path not in files:
                raise FileNotFoundError(path)
            yield files[path]

    j = {"id": "leer_z", "accion": "leer", "rutas": ["/output/z/strokes_errores.json"]}
    assert cola.check_queue([j]) == []
    assert cola.check_queue([{**j, "rutas": ["/output/z/video.mp4"]}]) != []           # text files only
    assert cola.check_queue([{**j, "rutas": ["output/../x.json"]}]) != []
    on = {"kaggle": {"ok": True, "motivo": "", "libres": 2}, "pc": {"ok": False}}
    assert cola.plan([j], {}, {}, on, DEC)[0][1] == "github"
    state = {}
    st = cola.read_job(Vol(), j, state, tmp_path, 0.0)
    assert st["estado"] == "hecho" and state["leer_z"] is st
    assert (tmp_path / "lecturas" / "leer_z" / "output__z__strokes_errores.json").read_bytes() == b'[{"t": 1}]'
    st = cola.read_job(Vol(), {**j, "rutas": ["/output/z/otro.json"]}, {}, tmp_path, 0.0)
    assert st["estado"] == "error" and "faltan" in st["resultado"]["nota"]


def test_coach_videos_on_a_kaggle_cpu_session(monkeypatch, tmp_path):
    """#304 (15-11): «investigar» runs the coaches' videos on a Kaggle CPU session: it needs its videos and Kaggle, it
    takes none of the 2 GPU sessions and books no GPU hours, and its folder comes to nube-logs once."""
    j = {"id": "inv", "accion": "investigar", "urls": "https://youtu.be/AAAAAAAAAAA"}
    assert not cola.check_queue([j])
    assert "necesita «urls»" in cola.check_queue([{**j, "urls": " "}])[0]
    assert "va en Kaggle" in cola.check_queue([{**j, "donde": "modal"}])[0]
    assert cola.estimate_h(j) == 0.0 and cola.run_path(j, "kaggle") == "/runs/kaggle_inv/estado.json"
    monkeypatch.setenv("KAGGLE_API_TOKEN", "t")
    monkeypatch.setenv("KAGGLE_USERNAME", "u")
    busy = {"g": {"estado": "en_marcha", "donde": "kaggle"}, "h": {"estado": "en_marcha", "donde": "kaggle"}}
    src = cola._sources(ROOT, {"kaggle_activo": True}, {**busy, "inv0": {"estado": "en_marcha", "donde": "kaggle",
                                                                          "accion": "investigar"}})
    assert src["kaggle"]["motivo"] == "ocupado con g, h" and src["kaggle_cpu"]["ok"] is True
    got = cola.plan([j, {"id": "p", "accion": "prueba", "partido": "m"}], {}, {"modal": {}}, src, NOV)
    assert got[0] == ("inv", "kaggle", "sesión de CPU: no gasta horas de GPU") and got[1][1] != "kaggle"
    off = cola._sources(ROOT, {"kaggle_activo": False})
    assert cola.plan([j], {}, {}, off, NOV)[0][1] == ""
    spend: dict = {}
    cola.record_launch({}, spend, j, "kaggle", "kaggle", NOV)
    assert not spend.get("kaggle")                                        # no GPU hours booked
    state = {"inv": {"estado": "en_marcha", "donde": "kaggle", "accion": "investigar", "lanzado_ts": NOV - 7200,
                     "arranco": "x"}}
    real = {"kaggle_real": {"usadas_h": 10.0, "total_h": 30.0, "ts": NOV}}
    assert cola.kaggle_room(real, NOV, state) == cola.kaggle_room(real, NOV, {})
    calls = []

    class R:
        returncode, stdout, stderr = 0, "ok", ""
    monkeypatch.setattr(cola, "_kaggle", lambda args: calls.append(args) or R())
    assert cola.kaggle_launch(j)
    launch = calls[-1]
    assert "--cpu" in launch and launch[launch.index("--urls") + 1] == j["urls"]
    assert launch[launch.index("--salida-remota") + 1] == "/runs/kaggle_inv"

    class Store:
        def __init__(self):
            self.got = []

        def get(self, remote, local_dir):
            self.got.append(remote)
            d = Path(local_dir) / "investigacion" / "AAAAAAAAAAA"
            d.mkdir(parents=True)
            for n in ("info.json", "dicho.txt", "f_001.jpg", "x.webm"):
                (d / n).write_text("x", encoding="utf-8")
            (Path(local_dir) / "investigacion" / "indice.json").write_text("[]", encoding="utf-8")
    store = Store()
    done = {"inv": {"estado": "hecho", "accion": "investigar", "ruta": "/runs/kaggle_inv/estado.json"},
            "otro": {"estado": "en_marcha", "accion": "investigar", "ruta": "/runs/kaggle_otro/estado.json"}}
    assert cola.copy_research(None, done, tmp_path, store) == ["inv"]
    assert store.got == ["/runs/kaggle_inv/investigacion"]
    out = tmp_path / "investigacion" / "inv"
    assert sorted(p.name for p in (out / "AAAAAAAAAAA").iterdir()) == ["dicho.txt", "f_001.jpg", "info.json"]
    assert (out / "indice.json").exists()
    assert cola.copy_research(None, done, tmp_path, store) == [] and len(store.got) == 1     # once


def test_the_report_goes_to_a_kaggle_cpu_session(monkeypatch):
    """21-11 (P0.5e): the report and audit, CPU only, run on a Kaggle CPU session when Modal cannot (out of credit) or
    when the job says so: no GPU hours, none of the GPU sessions; the notebook is told it is a CPU job."""
    j = {"id": "informe_beta2", "accion": "informe", "donde": "kaggle"}
    assert not cola.check_queue([j]) and cola.cpu_job(j) and cola.estimate_h(j) == 0.0
    assert cola.run_path(j, "kaggle") == "/runs/informe_beta2/estado.json"
    monkeypatch.setenv("KAGGLE_API_TOKEN", "t")
    monkeypatch.setenv("KAGGLE_USERNAME", "u")
    busy = {"g": {"estado": "en_marcha", "donde": "kaggle"}, "h": {"estado": "en_marcha", "donde": "kaggle"}}
    src = cola._sources(ROOT, {"kaggle_activo": True}, busy)
    assert cola.plan([j], {}, {"modal": {}}, src, NOV)[0] == ("informe_beta2", "kaggle",
                                                               "sesión de CPU: no gasta horas de GPU")
    calls = []

    class R:
        returncode, stdout, stderr = 0, "", ""
    monkeypatch.setattr(cola, "_kaggle", lambda a: calls.append(a) or R())
    assert cola.kaggle_launch(j)
    launch = calls[-1]
    assert launch[launch.index("--accion") + 1] == "informe" and "--cpu" in launch
    assert launch[launch.index("--salida-remota") + 1] == "/runs/informe_beta2"


def test_a_test_in_parts_cpu_gpu_cpu(monkeypatch):
    """T24 (15-11): ~39 % of a GPU session went to stages with the GPU idle. A test runs in parts, each a job: the CPU
    parts take no GPU hours nor GPU sessions; the later parts carry on in the first part's output folder."""
    g = "gauff"
    a = {"id": "pa", "accion": "prueba", "partido": g, "cpu": True, "etapas": ["probe", "scenes", "court", "audio"]}
    b = {"id": "pb", "accion": "prueba", "partido": g, "tras": "pa", "junto_a": "pa", "etapas": ["players", "fine"]}
    c = {"id": "pc", "accion": "prueba", "partido": g, "cpu": True, "tras": "pb", "junto_a": "pa",
         "etapas": ["views", "view_clips"]}
    assert not cola.check_queue([a, b, c])
    assert "solo vale para medir o para una parte" in cola.check_queue([{**a, "etapas": None, "cpu": True}])[-1]
    assert "lista de etapas" in cola.check_queue([{**a, "etapas": "probe"}])[0]
    assert "lista de etapas" in cola.check_queue([{"id": "x", "accion": "medir", "prueba": "raqueta", "etapas": ["a"]}])[0]
    assert "no es la primera parte" in cola.check_queue([a, {**b, "partido": "otro"}])[0]
    assert "no es la primera parte" in cola.check_queue([a, b, {**c, "junto_a": "pb"}])[0]
    assert "«junto_a» solo vale" in cola.check_queue([a, {**b, "tras": None}])[0]
    assert cola.cpu_job(a) and not cola.cpu_job(b) and cola.estimate_h(a) == 0.0
    assert cola.output_of(c, "kaggle") == cola.output_of(a, "kaggle") == f"/kaggle_pruebas/pa/output/{nube.TEST_PREFIX}{g}"
    assert cola.run_path(c, "kaggle") == "/runs/kaggle_pc/estado.json"
    whole = {"id": "gx", "accion": "partido", "partido": g, "etapas": ["view_clips"], "cpu": True, "aprobado": True}
    assert cola.run_path(whole, "kaggle") == "/runs/kaggle_gx/estado.json"      # never over the match's own run folder
    monkeypatch.setenv("KAGGLE_API_TOKEN", "t")
    monkeypatch.setenv("KAGGLE_USERNAME", "u")
    busy = {"g1": {"estado": "en_marcha", "donde": "kaggle"}, "g2": {"estado": "en_marcha", "donde": "kaggle"}}
    src = cola._sources(ROOT, {"kaggle_activo": True}, busy)
    got = dict((i, (s, w)) for i, s, w in cola.plan([a, b, c], {}, {"modal": {}}, src, NOV))
    assert got["pa"][0] == "kaggle" and got["pb"][0] == "" and "espera a pa" in got["pb"][1]
    got = dict((i, (s, w)) for i, s, w in cola.plan([a, b, c], {"pa": {"estado": "hecho"}}, {"modal": {}}, src, NOV))
    assert got["pb"][0] == "" and got["pb"][1].startswith("sin capacidad: kaggle: ocupado con g1, g2; Modal: las partes")
    got = dict((i, (s, w)) for i, s, w in cola.plan([a, b, c], {"pa": {"estado": "hecho"}, "pb": {"estado": "hecho"}},
                                                     {"modal": {}}, src, NOV))
    assert got["pc"][0] == "kaggle"
    assert cola.plan([{**a, "donde": "modal"}], {}, {"modal": {}}, {}, NOV)[0][1] == ""
    state, spend = {}, {}
    cola.record_launch(state, spend, a, "kaggle", "kaggle", NOV)
    assert state["pa"]["cpu"] is True and not spend.get("kaggle")
    assert cola._sources(ROOT, {"kaggle_activo": True}, {**busy, "g2": {}, **state})["kaggle"]["libres"] == 1
    calls = []

    class R:
        returncode, stdout, stderr = 0, "ok", ""
    monkeypatch.setattr(cola, "_kaggle", lambda args: calls.append(args) or R())
    for j, cpu, prev in ((a, True, False), (b, False, True), (c, True, True)):
        assert cola.kaggle_launch(j)
        L = calls[-1]
        assert ("--cpu" in L) is cpu and ("--previa" in L) is prev
        assert ("--sobre-lo-hecho" in L) is prev          # v31_c: a later part never runs the earlier one's stages
        assert L[L.index("--etapas") + 1] == ",".join(j["etapas"])
        assert L[L.index("--output-remoto") + 1] == "/kaggle_pruebas/pa/output"
    assert cola.kaggle_launch(whole)
    L = calls[-1]
    assert L[L.index("--salida-remota") + 1] == "/runs/kaggle_gx" and "--cpu" in L


def test_a_research_job_may_ask_for_dense_frames(monkeypatch):
    """#306 (15-11): to study a video's on-screen graphics, `cada: 1` asks for one frame per second; it reaches the
    notebook and the research script."""
    calls = []

    class R:
        returncode, stdout, stderr = 0, "", ""
    monkeypatch.setattr(cola, "_kaggle", lambda args: calls.append(args) or R())
    j = {"id": "inv", "accion": "investigar", "donde": "kaggle", "cada": 1, "urls": "https://youtu.be/AAAAAAAAAAA"}
    assert not cola.check_queue([j]) and cola.kaggle_launch(j)
    assert calls[-1][calls[-1].index("--cada") + 1] == "1"
    src = (ROOT / "cloud" / "kaggle" / "correr.py").read_text(encoding="utf-8")
    assert '["--cada", str(job["cada"])]' in src
    yr = (ROOT / "scripts" / "youtube_research.py").read_text(encoding="utf-8")
    assert "EVERY_S or max(3.0" in yr and '"--cada"' in yr


def test_a_job_can_ask_for_kaggles_p100(monkeypatch):
    """21-11: the T4s were queued for hours; a job may ask for the P100 (the same week's GPU hours)."""
    sys.path.insert(0, str(ROOT / "cloud" / "kaggle"))
    import cuaderno
    assert cuaderno.metadata("u", machine="p100")["machine_shape"] == "NvidiaTeslaP100"
    assert cuaderno.metadata("u")["machine_shape"] == "NvidiaTeslaT4"
    calls = []

    class R:
        returncode, stdout, stderr = 0, "", ""
    monkeypatch.setattr(cola, "_kaggle", lambda a: calls.append(a) or R())
    assert cola.kaggle_launch({"id": "m", "accion": "medir", "prueba": "raqueta", "donde": "kaggle", "maquina": "p100"})
    assert calls[-1][calls[-1].index("--maquina") + 1] == "p100"
    assert cola.kaggle_launch({"id": "m2", "accion": "medir", "prueba": "raqueta", "donde": "kaggle"})
    assert "--maquina" not in calls[-1]


def test_a_notebook_stuck_in_kaggles_queue_is_relaunched_when_a_newer_one_started():
    """21-11: two notebooks stayed «queued» for hours while a job launched after them started at once (Kaggle had free
    GPUs): after 45 min, with a newer job started, the stuck one goes to a new notebook without waiting 3 h."""
    st = {"lanzado_ts": NOV - 50 * 60, "intentos": 1}
    assert cola.kaggle_step(st, "queued", None, NOV) == ("nada", "")                     # alone: Kaggle may be busy
    act, why = cola.kaggle_step(st, "queued", None, NOV, newer_started=True)
    assert act == "relanzar" and "atascado" in why
    assert cola.kaggle_step({"lanzado_ts": NOV - 20 * 60}, "queued", None, NOV, True) == ("nada", "")
    assert cola.kaggle_step({"lanzado_ts": NOV - 4 * 3600}, "queued", None, NOV)[0] == "relanzar"


def test_a_part_also_waits_for_another_job_without_running_on_it():
    """21-11 (#311, the user: «sí»): Sinner's CPU part runs while Kaggle gives no GPU for its 10-min test; its GPU part
    waits for both (its earlier part, whose outputs it uses, and the test), so no GPU work of the match goes before its
    test."""
    on = {"kaggle": {"ok": True, "motivo": "", "libres": 2}, "kaggle_cpu": {"ok": True}, "pc": {"ok": False}}
    jobs = [{"id": "prueba_s", "accion": "prueba", "partido": "s", "donde": "kaggle"},
            {"id": "s_a", "accion": "partido", "partido": "s", "aprobado": True, "cpu": True, "donde": "kaggle",
             "etapas": ["probe", "scenes"]},
            {"id": "s_b", "accion": "partido", "partido": "s", "tras": "s_a", "espera_tambien": ["prueba_s"],
             "aprobado": True, "donde": "kaggle", "etapas": ["players", "fine"]}]
    assert not cola.check_queue(jobs)
    d = {i: (src, why) for i, src, why in cola.plan(jobs, {"s_a": {"estado": "hecho"}}, {}, on, DEC)}
    assert d["s_b"][0] == "" and "prueba_s (pendiente)" in d["s_b"][1] and "s_a" not in d["s_b"][1]
    d = {i: (src, why) for i, src, why in cola.plan(jobs, {"prueba_s": {"estado": "hecho"}}, {}, on, DEC)}
    assert d["s_b"][0] == "" and "s_a (pendiente)" in d["s_b"][1]
    d = {i: (src, why) for i, src, why in cola.plan(jobs, {"prueba_s": {"estado": "hecho"}, "s_a": {"estado": "hecho"}},
                                                    {}, on, DEC)}
    assert d["s_b"][0] == "kaggle"
    d = {i: (src, why) for i, src, why in cola.plan(jobs, {}, {}, on, DEC, "en espera")}
    assert d["prueba_s"][1] == "en espera"                                  # still the match's test
    assert "«espera_tambien»" in cola.check_queue([*jobs[:2], {**jobs[2], "espera_tambien": ["nada"]}])[0]
    assert "«espera_tambien»" in cola.check_queue([*jobs[:2], {**jobs[2], "espera_tambien": "prueba_s"}])[0]
    q = yaml.safe_load((ROOT / "config" / "cola_nube.yaml").read_text(encoding="utf-8"))
    by = {j["id"]: j for j in q["trabajos"]}
    assert not by["sinner_a"].get("tras") and by["sinner_b"]["espera_tambien"] == ["prueba_sinner_b"]


def test_a_notebook_already_in_kaggle_is_adopted_not_pushed_again(monkeypatch):
    """21-11 23:01: a pass pushed sinner_b's notebook and fell over before saving its state; the next ones pushed it again
    (refused: 2 sessions). A job never recorded whose notebook Kaggle has is adopted as launched by the last saved pass,
    so its results are taken (fresh) and it is never run twice; without a notebook, it is pushed as before."""
    job = {"id": "sinner_b", "accion": "partido", "partido": "s", "donde": "kaggle", "etapas": ["fine"], "aprobado": True}
    pushed = []
    monkeypatch.setattr(cola, "kaggle_launch", lambda j, slug=None: pushed.append(j["id"]) or True)
    for kst in ("running", "queued", "complete"):
        monkeypatch.setattr(cola, "kaggle_status", lambda jid, slug=None, k=kst: k)
        state, spend = {}, {}
        assert cola.kaggle_start(job, state, spend, NOV, NOV - 1800) == "adoptado"
        st = state["sinner_b"]
        assert st["estado"] == "en_marcha" and st["lanzado_ts"] == NOV - 1800 and st["cuaderno"] == cola.notebook_slug("sinner_b")
        assert kst in st["adoptado"] and not pushed
        res = {"estado": "hecho", "inicio": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(NOV - 1500))}
        assert cola.fresh(res, st)                                   # its own results are taken
    for kst in ("desconocido", "error"):           # «error»: the notebook a refused push leaves, no run of the job
        monkeypatch.setattr(cola, "kaggle_status", lambda jid, slug=None, k=kst: k)
        pushed.clear()
        state = {}
        assert cola.kaggle_start(job, state, {}, NOV, NOV - 1800) == "lanzado" and pushed == ["sinner_b"]
    assert state["sinner_b"]["lanzado_ts"] == NOV
    monkeypatch.setattr(cola, "kaggle_launch", lambda j, slug=None: False)
    cola.LAST_REFUSAL["text"] = "Maximum batch GPU session count of 2 reached."
    state = {}
    assert cola.kaggle_start(job, state, {}, NOV, NOV - 1800) == "rechazado" and "2 reached" in state["sinner_b"]["aviso"]


def test_a_failing_comparison_does_not_lose_the_pass(tmp_path, monkeypatch):
    """21-11 23:01: compare_job's import failed (numpy, not in the queue's runner) and the pass ended with no state
    saved. Now it is said in the job's row and the pass goes on (and equivalence uses the standard library only)."""
    src = (ROOT / "cloud" / "cola.py").read_text(encoding="utf-8")
    assert "except Exception as e:  # noqa: BLE001 — 21-11 23:01" in src
    import subprocess as sp
    import sys as _sys
    code = ("import sys\nclass B:\n def find_spec(self, n, p=None, t=None):\n  if n.split('.')[0] in ('numpy', 'pandas'):"
            " raise ImportError(n)\nsys.meta_path.insert(0, B())\nsys.path.insert(0, 'src')\n"
            "import tennisbio.infra.equivalence as e\nprint(e.trunk3d_summary([{'metrics': {'x_factor_3d_deg': 10}},"
            " {'metrics': {'x_factor_3d_deg': 14}}])['x_factor_3d_deg'])")
    r = sp.run([_sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-500:]
    assert "'golpes': 2" in r.stdout and "'mad': 2.0" in r.stdout


def test_a_long_log_is_read_by_its_end(tmp_path, monkeypatch):
    """22-11: sinner_b2 ended in «error» with no reason in its state; the reason is at the end of its log, which the
    reading cut away (it kept the first 512 KB). A long log keeps its end; a JSON, its start."""
    import types
    data = {"/runs/x/log.txt": b"a" * cola.READ_MAX_BYTES + b"Traceback: MemoryError", "/runs/x/estado.json": b"{" + b" " * cola.READ_MAX_BYTES}

    class S:
        def __init__(self, *a):
            pass

        def read_bytes(self, path):
            return data.get(path)
    monkeypatch.setitem(sys.modules, "almacen", types.SimpleNamespace(ModalStorage=S))
    state = {}
    st = cola.read_job(None, {"id": "leer_x", "rutas": list(data)}, state, tmp_path, NOV)
    out = tmp_path / "lecturas" / "leer_x"
    assert (out / "runs__x__log.txt").read_bytes().endswith(b"MemoryError")
    assert (out / "runs__x__estado.json").read_bytes().startswith(b"{")
    assert st["estado"] == "hecho" and "sus últimos" in st["resultado"]["nota"] and "cortado" in st["resultado"]["nota"]


def test_a_job_in_error_without_a_reason_gets_it_from_its_log():
    """22-11 (#312): sinner_b2 ended «error» with no reason (the audit's queue check fails on a silent error); the
    queue reads the end of its log once and says why; a job with its reason, or without a log, is not read again."""
    log = (b"ventana: pasa\nFatal Python error: Segmentation fault\n\nCurrent thread (most recent call first):\n"
           b'  File "/v/numba/np/ufunc/gufunc.py", line 263 in __call__\n  File "/r/src/tennisbio/impacts.py", line 22 in audio_onsets\n')
    state = {"sinner_b2": {"estado": "error", "ruta": "/runs/kaggle_sinner_b2/estado.json", "resultado": {"estado": "error"}},
             "x": {"estado": "error", "ruta": "/runs/x/estado.json", "resultado": {"nota": "cancelado: motivo"}},
             "y": {"estado": "error", "ruta": "/runs/y/estado.json"}, "z": {"estado": "hecho", "ruta": "/runs/z/estado.json"}}
    reads = []

    def read(path):
        reads.append(path)
        if path == "/runs/kaggle_sinner_b2/log.txt":
            return log
        raise FileNotFoundError(path)
    assert cola.explain_errors(state, read) == ["sinner_b2", "y"]
    assert state["sinner_b2"]["resultado"]["nota"].startswith("(de su registro) el intérprete cayó (Segmentation fault)")
    assert "impacts.py:22" in state["sinner_b2"]["resultado"]["nota"]
    assert state["y"]["resultado"]["nota"] == "(de su registro) sin registro en el volumen (FileNotFoundError)"
    assert state["x"]["resultado"]["nota"] == "cancelado: motivo" and reads == ["/runs/kaggle_sinner_b2/log.txt", "/runs/y/log.txt"]
    assert cola.explain_errors(state, read) == [] and len(reads) == 2           # once


def test_the_video_of_an_accepted_match_is_deleted_only_when_switched_on(tmp_path):
    """T22 (#312, point 4): the video of a match the latest cloud audit accepts goes from the volume (its results stay);
    a match with an unmet check that names it keeps its video; off by default until the 6 matches are closed."""
    from tennisbio.infra.storage import LocalStorage
    vol = tmp_path / "vol"
    (vol / "videos").mkdir(parents=True)
    for v in ("a.mp4", "b.mp4", "c.mp4"):
        (vol / "videos" / v).write_bytes(b"v")
    (vol / "output" / "auditoria").mkdir(parents=True)
    items = [{"name": f"Partido {m}: salida de cada etapa", "status": "ok"} for m in ("ma", "mb", "mc")]
    items += [{"name": f"Fallos por niveles: {m}", "status": "ok"} for m in ("ma", "mb", "mc")]
    items += [{"name": "Etapas con errores", "status": "falta", "detail": "mb: fine"}]
    (vol / "output" / "auditoria" / "auditoria.json").write_text(json.dumps({"items": items}), encoding="utf-8")
    store = LocalStorage(vol)
    catalog = [{"id": "ma", "analizado": True, "video": "a.mp4"}, {"id": "mb", "analizado": True, "video": "b.mp4"},
               {"id": "mc", "analizado": False, "video": "c.mp4"}]
    assert cola.accepted_matches(json.loads((vol / "output" / "auditoria" / "auditoria.json").read_text()), ["ma", "mb", "mx"]) == ["ma"]
    gone = set()
    assert cola.delete_accepted_videos(store, catalog, gone) == ["ma"] and gone == {"ma"}
    assert not (vol / "videos" / "a.mp4").exists() and (vol / "videos" / "b.mp4").exists() and (vol / "videos" / "c.mp4").exists()
    assert cola.delete_accepted_videos(store, catalog, gone) == []                 # once
    q = yaml.safe_load((ROOT / "config" / "cola_nube.yaml").read_text(encoding="utf-8"))
    assert q["borrar_videos_aceptados"] is False                                   # until the 6 matches are closed


def test_a_read_keeps_only_the_lines_of_a_log_that_match(tmp_path, monkeypatch):
    """22-11: F3Set's run logs hours of windows; to see why two far strokes were lost, only the far windows' lines."""
    import types
    data = {"/runs/f/log.txt": b"ventana w1_10 (near, 1 candidatos): pasa\nventana w2_10 (far, 1 candidatos): jugadora lejana no encontrada\notra\n"}

    class S:
        def __init__(self, *a):
            pass

        def read_bytes(self, path):
            return data.get(path)
    monkeypatch.setitem(sys.modules, "almacen", types.SimpleNamespace(ModalStorage=S))
    st = cola.read_job(None, {"id": "leer_f", "rutas": ["/runs/f/log.txt"], "filtro": r"\(far"}, {}, tmp_path, NOV)
    assert st["estado"] == "hecho"
    assert (tmp_path / "lecturas" / "leer_f" / "runs__f__log.txt").read_text() == "ventana w2_10 (far, 1 candidatos): jugadora lejana no encontrada"
    assert "«filtro»" in cola.check_queue([{"id": "x", "accion": "leer", "rutas": ["/a.txt"], "filtro": "("}])[0]


def test_a_measure_of_some_f3set_compilations_says_which(monkeypatch):
    """28-11 (B4): «compilaciones» reaches the notebook (cloud/kaggle/cuaderno.py --compilaciones)."""
    calls = []

    class R:
        returncode, stdout, stderr = 0, "ok", ""
    monkeypatch.setattr(cola, "_kaggle", lambda args: calls.append(args) or R())
    assert cola.kaggle_launch({"id": "medir_f3set_dubai", "accion": "medir", "prueba": "f3set", "compilaciones": "Dubai"})
    launch = calls[-1]
    assert launch[launch.index("--compilaciones") + 1] == "Dubai"
    assert cola.kaggle_launch({"id": "medir_f3set", "accion": "medir", "prueba": "f3set"})
    assert "--compilaciones" not in calls[-1]


def test_the_applications_review_may_run_on_modal():
    """05-12 (#314): with no Kaggle session starting, the application's review («medir» «app») goes to Modal
    (cloud/modal_app.py revisar_app); the other proofs of concept stay on Kaggle."""
    on = {"modal": {"ok": True}, "kaggle": {"ok": False, "motivo": "sin sesiones"}}
    spend: dict = {}
    cola.set_base(spend, {"2026-12": 0.0})
    app = {"id": "revisar_app_modal", "accion": "medir", "prueba": "app", "donde": "modal"}
    other = {"id": "medir_bola", "accion": "medir", "prueba": "bola", "donde": "modal"}
    now = time.mktime((2026, 12, 5, 12, 0, 0, 0, 0, 0))
    d = {i: (src, why) for i, src, why in cola.plan([app, other], {}, spend, on, now)}
    assert d["revisar_app_modal"][0] == "modal"
    assert d["medir_bola"][0] == "" and "Kaggle" in d["medir_bola"][1]
    src = (ROOT / "cloud" / "modal_app.py").read_text(encoding="utf-8")
    assert "def revisar_app(" in src and "LocalStorage(DATA)" in src and "playwright install --with-deps chrome" in src


def test_the_f3set_validation_may_run_on_modal_in_its_own_folder():
    """06-12 (M6): the F3Set validation («medir» «f3set») goes to Modal (cloud/modal_app.py f3set) with its own cost
    estimate, and its status in /runs/<id>/ (the folder f3set(tag=id) writes); on Kaggle it keeps Kaggle's folder."""
    on = {"modal": {"ok": True}, "kaggle": {"ok": False, "motivo": "sin sesiones"}}
    spend: dict = {}
    cola.set_base(spend, {"2026-12": 0.0})
    job = {"id": "f3set_m6", "accion": "medir", "prueba": "f3set", "donde": "modal"}
    now = time.mktime((2026, 12, 6, 12, 0, 0, 0, 0, 0))
    d = {i: (src, why) for i, src, why in cola.plan([job], {}, spend, on, now)}
    assert d["f3set_m6"][0] == "modal" and f"{cola.USD_F3SET:.2f} $" in d["f3set_m6"][1]
    assert cola.run_path(job, "modal") == "/runs/f3set_m6/estado.json"
    assert cola.run_path(job, "kaggle") == "/runs/kaggle_f3set_m6/estado.json"
    src = (ROOT / "cloud" / "cola.py").read_text(encoding="utf-8")
    assert 'from_name(APP, "f3set").spawn(tag=j["id"]' in src


def test_the_measures_from_saved_windows_run_on_modal_probe_first():
    """06-12 (task #44): «medir» «medidas» (cloud/modal_app.py medidas) goes to Modal in its own folder; the probe (the
    default) costs pennies, the recompute its own estimate."""
    on = {"modal": {"ok": True}, "kaggle": {"ok": False, "motivo": "sin sesiones"}}
    spend: dict = {}
    cola.set_base(spend, {"2026-12": 0.0})
    probe = {"id": "medidas_sondeo", "accion": "medir", "prueba": "medidas", "donde": "modal"}
    full = {"id": "medidas_6", "accion": "medir", "prueba": "medidas", "sondear": False, "donde": "modal"}
    now = time.mktime((2026, 12, 6, 12, 0, 0, 0, 0, 0))
    d = {i: (src, why) for i, src, why in cola.plan([probe, full], {}, spend, on, now)}
    assert d["medidas_sondeo"][0] == "modal" and d["medidas_6"][0] == "modal"
    assert cola.estimate_usd(probe) == cola.USD_MEDIDAS["sondear"] < cola.estimate_usd(full)
    assert cola.run_path(full, "modal") == "/runs/medidas_6/estado.json"
    assert cola.check_queue([probe, full]) == []
    src = (ROOT / "cloud" / "cola.py").read_text(encoding="utf-8")
    assert 'from_name(APP, "medidas").spawn(tag=j["id"], sondear=' in src
    assert "def medidas(tag" in (ROOT / "cloud" / "modal_app.py").read_text(encoding="utf-8")


def test_the_kaggle_inventory_lists_our_notebooks_and_deletes_the_stuck_ones(tmp_path):
    """05-12 (#314): every notebook of ours with Kaggle's state; with borrar_atascados, the queued or running ones that no
    running job owns are deleted (never tennisbio-cola, never a running job's own)."""
    import types
    calls = []
    listing = "\n".join(json.dumps(x) for x in [
        {"slug": "tennisbio-a", "estado": "queued"}, {"slug": "tennisbio-b", "estado": "complete"},
        {"slug": "tennisbio-mine", "estado": "running"}, {"slug": "tennisbio-cola", "estado": "running"}])

    def k(args):
        calls.append(args)
        return types.SimpleNamespace(returncode=0, stdout=listing if args == ["listar"] else "", stderr="")
    state = {"j": {"estado": "en_marcha", "cuaderno": "tennisbio-mine"}}
    st = cola.inventory_job({"id": "inv", "accion": "inventario", "borrar_atascados": True}, state, tmp_path, NOV, k)
    assert st["estado"] == "hecho" and "4 cuadernos" in st["resultado"]["nota"]
    assert [c for c in calls if c[0] == "borrar"] == [["borrar", "--slug", "tennisbio-a"]]
    assert json.loads((tmp_path / "kaggle_cuadernos.json").read_text(encoding="utf-8"))["borrados"] == ["tennisbio-a (0)"]
    assert cola.check_queue([{"id": "inv", "accion": "inventario"}]) == []
