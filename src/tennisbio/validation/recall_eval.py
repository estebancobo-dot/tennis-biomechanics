"""Stroke recall benchmark: every annotated stroke of the player (F3Set-Tennis), followed through the
match pipeline to the step where it is lost.

The match pipeline (stages: scenes → players → identity → candidates → fine) runs on a "compilation"
of the broadcast: the annotated points of each match (with a few seconds before and after), joined in
one video, so it is processed exactly as a full match is (main camera, identity by the scoreboard,
replays, candidates, gate, ball, confirmation). Every annotated stroke of hers is then placed in the
outputs of each stage, in this order (the first that fails is where it was lost):

1. fuera_de_camara      its instant is not in a main-camera shot (scenes.json)
2. sin_seguimiento      no tracked run of the near player covers it (players / identity runs): no
                        candidate of either end can come from there
3. repeticion           the run is taken as a replay (scoreboard missing, or a slower / silent repeat
                        of an earlier path: the same rule as st_candidates)
4. identidad_sin_decidir / identidad_equivocada
                        the run's near_is_target is None, or says the wrong player is near
5. no_candidato         no candidate of her end within CONFIRM_TOL_S
6. error / lejana_no_encontrada / sin_ventana
                        her window failed, the far player was not found in it, or no window record
7. criba_sin_golpe      the gate dropped the window (no ball hit of her end near the candidates)
8. bola_no_vista        the window was analysed but the stroke was not confirmed, with the ball seen in
                        fewer than SEEN_NEEDED of the frames around it
9. no_confirmado        analysed, ball seen, not confirmed (pose / fusion)
10. encontrado          a stroke of hers in strokes.json within `tol` of the annotated contact
    encontrado_dudoso    not in strokes.json but in strokes_doubtful.json (a run of undecided identity,
                         analysed in full and kept apart): not lost, not yet counted as hers

Nothing here changes what the pipeline detects: the replay rule is recomputed from the stage outputs with
the same helpers, and the windows are read from the fine stage's own log lines.
"""
from __future__ import annotations

import json
import re
import warnings
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .. import match_files as _mf
from .impact_eval import clip_bounds, parse_label

REPLAY_WHY = ("sin_marcador", "lenta", "sin_sonido")      # stages.run_replay_reasons
KINDS = {"serve": "saque", "forehand": "derecha", "backhand": "revés", "volley_other": "volea / remate / otro"}
SIDES = {"near": "cercana", "far": "lejana"}
STEPS = {
    "fuera_de_camara": "fuera de la cámara principal",
    "sin_seguimiento": "jugadora cercana no seguida (sin tramo)",
    "repeticion": "descartado como repetición",
    "repeticion_sin_marcador": "descartado como repetición: toma sin marcador",
    "repeticion_lenta": "descartado como repetición: el mismo recorrido, más lento",
    "repeticion_sin_sonido": "descartado como repetición: el mismo recorrido, sin sonido",
    "identidad_sin_decidir": "identidad sin decidir",
    "identidad_equivocada": "identidad equivocada",
    "no_candidato": "no es candidato",
    "error": "error al procesar la ventana",
    "lejana_no_encontrada": "jugadora lejana no encontrada en la ventana",
    "sin_ventana": "sin ventana de la pasada fina (p. ej. su candidato fue a la de los dudosos)",
    "criba_sin_golpe": "criba «sin golpe» (sin pose)",
    "bola_no_vista": "bola no vista y no confirmado",
    "no_confirmado": "no confirmado (bola vista)",
    "encontrado_dudoso": "encontrado, de identidad dudosa (apartado)",
    "encontrado": "encontrado",
}
FOUND = ("encontrado", "encontrado_dudoso")
LOST = [k for k in STEPS if k not in FOUND]


# 06-12 (M6): each technique F3Set annotates, against how the analysis labels the stroke it found. None = the
# analysis has no label for it (said, never guessed). Lob and drop shot: situations.shot_kind (06-12, #209, #210)
TECHNIQUE_KEYS = ("swing", "contact_type", "play", "shot_kind", "approach")
TECHNIQUES = {
    "serve": ("saque", lambda e: e.get("shot") == "serve", lambda r: r.get("pred_stroke") in ("serve", "overhead")),
    "return": ("resto", lambda e: e.get("shot") == "return", lambda r: (r.get("pred_classes") or {}).get("play") == "resto"),
    "slice": ("cortado", lambda e: e.get("technique") == "slice" and e.get("shot") != "serve",
              lambda r: str((r.get("pred_classes") or {}).get("swing") or "").startswith("cortado")),
    "volley": ("volea", lambda e: e.get("technique") == "volley",
               lambda r: str((r.get("pred_classes") or {}).get("contact_type") or "").startswith("volea")),
    # 06-12: the analysis's «overhead» is the serve too; a smash is an overhead that is not her first shot of the point
    # (f3set_m6 counted her 131 serves as smashes)
    "smash": ("remate", lambda e: e.get("technique") == "smash",
              lambda r: r.get("pred_stroke") == "overhead" and (r.get("pred_shot_in_point") or 1) > 1),
    "lob": ("globo", lambda e: e.get("technique") == "lob", lambda r: (r.get("pred_classes") or {}).get("shot_kind") == "globo"),
    "drop": ("dejada", lambda e: e.get("technique") == "drop",
             lambda r: (r.get("pred_classes") or {}).get("shot_kind") == "dejada"),
    # 06-12 (M6, #186): the approach shot (F3Set's «approach»; ours: she moves towards the net, technique «approach»)
    "approach": ("subida a la red", lambda e: e.get("approach") is True and e.get("shot") != "serve",
                 lambda r: (r.get("pred_classes") or {}).get("approach") is True),
}


def technique_summary(attr: list[dict]) -> dict:
    """Per annotated technique of hers: annotated, found, recall; among the found, how many the analysis labels the
    same (agreement) and how many strokes of other techniques it labels as this one (false labels). «labels»: False
    when the analysis has no such label (the screen says it is not classified). The labels as the report shows them:
    an overhead keeps no groundstroke class (situations.GROUNDSTROKE_ONLY), also in rows saved before 06-12."""
    from ..situations import GROUNDSTROKE_ONLY

    attr = [r if r.get("pred_stroke") != "overhead" else
            {**r, "pred_classes": {k: v for k, v in (r.get("pred_classes") or {}).items() if k not in GROUNDSTROKE_ONLY}}
            for r in attr]
    found = [r for r in attr if r["step"] == "encontrado"]
    out = {}
    for k, (name, is_t, says) in TECHNIQUES.items():
        rows = [r for r in attr if is_t(r)]
        hit = [r for r in found if is_t(r)]
        d = {"name": name, "gt": len(rows), "found": len(hit), "recall": _rate(len(hit), len(rows)), "labels": says is not None}
        if says is not None:
            same = sum(bool(says(r)) for r in hit)
            false = sum(bool(says(r)) for r in found if not is_t(r))
            d.update(agree=same, agreement=_rate(same, len(hit)), false_labels=false,
                     precision=_rate(same, same + false))
            # 06-12: what the false labels were (the annotation) and what the analysis said of the missed ones: the
            # error's source in the next run's own numbers (labels only, no images)
            d["false_from"] = _top(_label(r) for r in found if not is_t(r) and says(r))
            d["false_said"] = _top(_said(r) for r in found if not is_t(r) and says(r))
            d["missed_as"] = _top(_said(r) for r in hit if not says(r))
        if k in DIAG_OF:                         # the measure behind the label: the annotated ones against the rest
            key = f"pred_{DIAG_OF[k]}"
            d["measure"] = {"key": DIAG_OF[k], "annotated": sorted(r[key] for r in hit if _isnum(r.get(key))),
                            "others": _quartiles([r[key] for r in found if not is_t(r) and _isnum(r.get(key))])}
        out[k] = d
    return out


def _isnum(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _quartiles(xs: list) -> list | None:
    return [round(float(v), 2) for v in np.percentile(xs, [25, 50, 75])] if len(xs) >= 4 else None


def _label(e: dict) -> str:
    return f"{e.get('shot') or '?'}/{e.get('technique') or '?'}"


def _said(r: dict) -> str:
    c = r.get("pred_classes") or {}
    return f"{r.get('pred_stroke') or '?'}: " + ", ".join(f"{k} {c[k]}" for k in TECHNIQUE_KEYS if c.get(k) not in (None, ""))


def _top(xs, n: int = 4) -> list[list]:
    from collections import Counter
    return [[k, v] for k, v in Counter(xs).most_common(n)]


# 06-12 (M7): the point around each found stroke. F3Set annotates every shot of the point and its outcome (in / winner /
# forced-err / unforced-err): the rally length (#185) and winner / error, forced or not (#187), against the analysis
POINT_KEYS = ("outcome", "shot_in_point", "shots_in_point", "intent", "outcome_by")
# 06-12 (informe_16: approach 2 of 9): the measures a technique label is decided from, kept with each found stroke so the
# next run says where the annotated ones fall (numbers only): the approach is «moves_to_net», more than 1.5 m forward
# in the second after her impact (footwork.recovery_dy_m), and where she hit it from (court y, m from her baseline)
DIAG_KEYS = ("recovery_dy_m", "court_y_m")
DIAG_OF = {"approach": "recovery_dy_m"}
OUTCOME_OURS = {"out": "error", "net": "error", "winner": "winner", "rally": "in"}
OUTCOME_GT = {"in": "in", "winner": "winner", "forced-err": "error", "unforced-err": "error"}


def forced_by_situation(intent: str | None) -> bool | None:
    """The proposal measured here for «forced or not» (#187): an error in defence is forced, otherwise unforced. Shown
    only if it agrees with F3Set's annotation (audit «Ganador / error, forzado o no, frente a F3Set»)."""
    return None if intent is None else intent == "defensa"


def rally_summary(attr: list[dict]) -> dict:
    """Her shots in the point and her shot number, among the found strokes where the analysis counted them (it does only
    when the point is seen from its start): exact and within one shot."""
    rows = [r for r in attr if r["step"] == "encontrado" and r.get("her_n") is not None]
    n = [r for r in rows if r.get("pred_shots_in_point") is not None]
    k = [r for r in rows if r.get("pred_shot_in_point") is not None]
    return {"found": len(rows), "counted": len(n), "coverage": _rate(len(n), len(rows)),
            "length_exact": _rate(sum(r["pred_shots_in_point"] == r["her_n"] for r in n), len(n)),
            "length_within_1": _rate(sum(abs(r["pred_shots_in_point"] - r["her_n"]) <= 1 for r in n), len(n)),
            "number_exact": _rate(sum(r["pred_shot_in_point"] == r["her_k"] for r in k), len(k)),
            "median_abs_error": (float(np.median([abs(r["pred_shots_in_point"] - r["her_n"]) for r in n])) if n else None)}


def outcome_summary(attr: list[dict]) -> dict:
    """Her shot's outcome (ours: error / winner / in) against the annotated one, among the found strokes; per class its
    recall and precision; and, among the errors both call errors, forced or not by the situation (forced_by_situation)."""
    rows = [r for r in attr if r["step"] == "encontrado" and OUTCOME_GT.get(r.get("outcome"))]
    known = [r for r in rows if OUTCOME_OURS.get(r.get("pred_outcome"))]
    gt = lambda r: OUTCOME_GT[r["outcome"]]
    ours = lambda r: OUTCOME_OURS[r["pred_outcome"]]
    conf = {}
    for r in known:
        key = f"{gt(r)}->{ours(r)}"
        conf[key] = conf.get(key, 0) + 1
    per = {}
    for c in ("error", "winner", "in"):
        tp = sum(gt(r) == c and ours(r) == c for r in known)
        per[c] = {"gt": sum(gt(r) == c for r in rows), "recall": _rate(tp, sum(gt(r) == c for r in known)),
                  "precision": _rate(tp, sum(ours(r) == c for r in known))}
    # 06-12 (informe_16: winner recall 2 %, error 53 %): of each annotated outcome we missed, what we said and why
    # (outcome.BY, the reading that decided it; «sin decidir» when nothing did)
    missed = {c: _top(f"{OUTCOME_OURS.get(r.get('pred_outcome')) or 'sin decidir'} ({r.get('pred_outcome_by') or '—'})"
                      for r in rows if gt(r) == c and OUTCOME_OURS.get(r.get("pred_outcome")) != c)
              for c in ("error", "winner")}
    errs = [r for r in known if gt(r) == ours(r) == "error" and forced_by_situation(r.get("pred_intent")) is not None]
    forced_ok = sum(forced_by_situation(r["pred_intent"]) == (r["outcome"] == "forced-err") for r in errs)
    return {"annotated": len(rows), "known": len(known), "coverage": _rate(len(known), len(rows)),
            "agreement": _rate(sum(gt(r) == ours(r) for r in known), len(known)), "by_class": per,
            "confusion": dict(sorted(conf.items())), "missed": missed,
            "forced": {"errors": len(errs), "agree": forced_ok, "agreement": _rate(forced_ok, len(errs)),
                       "annotated_forced": sum(r["outcome"] == "forced-err" for r in errs)}}


def stroke_kind(shot: str, hand: str, technique: str) -> str:
    """serve / forehand / backhand / volley_other of an F3Set stroke."""
    if shot == "serve":
        return "serve"
    if technique in ("volley", "smash") or hand not in ("fh", "bh"):
        return "volley_other"
    return "forehand" if hand == "fh" else "backhand"


def player_points(clips: list[dict], player: str) -> list[dict]:
    """The annotated points of the player's matches: one dict per point with every stroke of both
    players (source frames), who hit it (target / opponent), her end and the stroke kind."""
    pl = player.lower()
    out = []
    for c in clips:
        if pl not in (c["near_name"] + c["far_name"]).lower():
            continue
        name, a, b = clip_bounds(c["video"])
        near_is_her = pl in c["near_name"].lower()
        evs = []
        for e in c["events"]:
            g = parse_label(e["frame"], e["label"])
            her = (g.side == "near") == near_is_her
            evs.append({"frame": a + g.frame, "side": g.side, "who": "target" if her else "opponent",
                        "kind": stroke_kind(g.shot, g.hand, g.technique), "shot": g.shot, "technique": g.technique,
                        "outcome": g.outcome, "approach": g.approach, "label": e["label"]})
        # 06-12 (M7, #185): her shot number in the point and her shots in it (what the analysis counts)
        mine = sorted((e for e in evs if e["who"] == "target"), key=lambda e: e["frame"])
        for k, e in enumerate(mine, 1):
            e["her_k"], e["her_n"] = k, len(mine)
        out.append({"id": c["video"], "video": name, "a": a, "b": b, "fps": float(c["fps"]),
                    "near_is_target": near_is_her, "opponent": c["far_name"] if near_is_her else c["near_name"],
                    "events": evs})
    return sorted(out, key=lambda p: (p["video"], p["a"]))


def all_points(clips: list[dict]) -> list[dict]:
    """Every annotated point of every match (training data of tennisbio.spotting): one dict per point with
    its strokes (source frames, end, kind) and the two players' names."""
    out = []
    for c in clips:
        name, a, b = clip_bounds(c["video"])
        evs = []
        for e in c["events"]:
            g = parse_label(e["frame"], e["label"])
            evs.append({"frame": a + g.frame, "side": g.side, "who": "opponent",
                        "kind": stroke_kind(g.shot, g.hand, g.technique), "shot": g.shot, "technique": g.technique,
                        "label": e["label"]})
        out.append({"id": c["video"], "video": name, "a": a, "b": b, "fps": float(c["fps"]), "near_is_target": False,
                    "near_name": c["near_name"], "far_name": c["far_name"], "events": evs})
    return sorted(out, key=lambda p: (p["video"], p["a"]))


def plan_segments(points: list[dict], pre_s: float = 6.0, post_s: float = 3.0, join_gap_s: float = 2.0) -> list[dict]:
    """Seconds of the source video to take for a set of points of ONE video: each point from pre_s
    before its first annotated frame (serve preparation: identity and the split step need it) to post_s
    after its last; overlapping or nearly touching pieces are joined. [{src_t0, src_t1, points: [ids]}]"""
    segs = []
    for p in sorted(points, key=lambda p: p["a"]):
        t0, t1 = max(0.0, p["a"] / p["fps"] - pre_s), p["b"] / p["fps"] + post_s
        if segs and t0 - segs[-1]["src_t1"] <= join_gap_s:
            segs[-1]["src_t1"] = max(segs[-1]["src_t1"], t1)
            segs[-1]["points"].append(p["id"])
        else:
            segs.append({"src_t0": round(t0, 3), "src_t1": round(t1, 3), "points": [p["id"]]})
    return segs


def simulated_pick(points: list[dict], segs: list[dict], min_s: float = 3.0) -> dict | None:
    """The user's identity click (19-10), simulated for the benchmark from the annotations: the middle of
    the first point of at least min_s seconds and who is near there. {"t", "near_is_her", "simulated"}."""
    by_id = {p["id"]: p for p in points}
    for s in segs:
        for pid in s["points"]:
            p = by_id.get(pid)
            if p and (p["b"] - p["a"]) / p["fps"] >= min_s:
                mid = (p["a"] + p["b"]) / 2 / p["fps"]
                return {"t": round(s["offset"] + mid - s["src_t0"], 3), "near_is_her": bool(p["near_is_target"]),
                        "simulated": True}
    return None


def place_events(points: list[dict], segs: list[dict]) -> tuple[list[dict], list[tuple[float, float]]]:
    """Annotated strokes in compilation time (segments with their `offset`: start in the compilation),
    and the annotated spans (first to last frame of each point) in compilation time."""
    by_id = {p["id"]: p for p in points}
    evs, spans = [], []
    for s in segs:
        for pid in s["points"]:
            p = by_id[pid]
            to_c = lambda f: s["offset"] + f / p["fps"] - s["src_t0"]
            spans.append((round(to_c(p["a"]), 3), round(to_c(p["b"]), 3)))
            for e in p["events"]:
                evs.append({**e, "t": round(to_c(e["frame"]), 3), "point": pid})
    return sorted(evs, key=lambda e: e["t"]), spans


@dataclass
class Outputs:
    """What the stages left for one compilation (times in seconds of the compilation)."""
    main_shots: list = field(default_factory=list)        # [(t0, t1)] main camera
    runs: list = field(default_factory=list)              # [{t0, t1, near_is_target, method, replay, ...}]
    cands: list = field(default_factory=list)             # [{t, side, target}]
    windows: list = field(default_factory=list)           # [{t0, dur, side, passed, reason}]
    errors: list = field(default_factory=list)            # [t] candidates whose window failed
    strokes: list = field(default_factory=list)           # [{t, side, stroke}] her confirmed strokes
    doubtful: list = field(default_factory=list)          # [{t, side, stroke}] strokes of undecided identity
    ball_seen: object = None                              # f(window, t) → fraction of frames with the ball, or None
    notes: list = field(default_factory=list)


def _inside(t: float, spans) -> bool:
    return any(a <= t < b for a, b in spans)


def _run_at(runs, t):
    return next((r for r in runs if r["t0"] <= t < r["t1"]), None)


def match_strokes(strokes: list[dict], events: list[dict], tol: float) -> dict:
    """Greedy one-to-one matching of predicted strokes to annotated ones (closest first, ±tol s, same
    end). Returns {event index: stroke index}."""
    pairs = sorted((abs(s["t"] - e["t"]), i, j) for j, s in enumerate(strokes) for i, e in enumerate(events)
                   if abs(s["t"] - e["t"]) <= tol and s.get("side", "near") == e["side"])
    used_e, used_s, out = set(), set(), {}
    for _, i, j in pairs:
        if i not in used_e and j not in used_s:
            used_e.add(i)
            used_s.add(j)
            out[i] = j
    return out


def attribute(events: list[dict], out: Outputs, tol: float = 0.2, cand_tol: float = 0.4) -> list[dict]:
    """The step where each annotated stroke of hers is lost ("encontrado" when found). events: all
    annotated strokes (both players) in compilation time; returns her strokes with "step", the run's
    identity and the matched stroke."""
    from ..impacts import SEEN_NEEDED

    hers = [e for e in events if e["who"] == "target"]
    matched = match_strokes(out.strokes, hers, tol)
    rest = [i for i in range(len(hers)) if i not in matched]
    doubt = {rest[i]: j for i, j in match_strokes(out.doubtful, [hers[k] for k in rest], tol).items()}
    res = []
    for i, e in enumerate(hers):
        t, side = e["t"], e["side"]
        r = _run_at(out.runs, t)
        info = {**e, "run_method": None if r is None else r.get("method"),
                "run_identity": None if r is None else r.get("near_is_target")}
        if r is not None:
            truth = side == "near"
            info["identity_ok"] = None if r.get("near_is_target") is None else r["near_is_target"] == truth
        if i in matched:
            s = out.strokes[matched[i]]
            res.append({**info, "step": "encontrado", "pred_stroke": s.get("stroke"), "dt": round(s["t"] - t, 3),
                        "pred_classes": {k: v for k, v in (s.get("classes") or {}).items() if k in TECHNIQUE_KEYS},
                        **{f"pred_{k}": s.get(k) for k in POINT_KEYS + DIAG_KEYS}})
            continue
        if i in doubt:
            s = out.doubtful[doubt[i]]
            res.append({**info, "step": "encontrado_dudoso", "pred_stroke": s.get("stroke"), "dt": round(s["t"] - t, 3)})
            continue
        if out.main_shots and not _inside(t, out.main_shots):
            step = "fuera_de_camara"
        elif r is None:
            step = "sin_seguimiento"
        elif r.get("replay"):
            step = f"repeticion_{r['replay_reason']}" if r.get("replay_reason") in REPLAY_WHY else "repeticion"
        elif r.get("near_is_target") is None:
            step = "identidad_sin_decidir"
        elif not info["identity_ok"]:
            step = "identidad_equivocada"
        else:
            cs = [c for c in out.cands if c.get("side", "near") == side and abs(c["t"] - t) <= cand_tol and c.get("target")]
            if not cs:
                step = "no_candidato"
            else:
                c = min(cs, key=lambda c: abs(c["t"] - t))
                w = next((w for w in out.windows if w["side"] == side and w["t0"] - 1e-3 <= c["t"] <= w["t0"] + w["dur"] + 1e-3), None)
                if any(abs(x - c["t"]) < 1e-3 for x in out.errors):
                    step = "error"
                elif w is None:
                    # 22-11: no window of the fine pass holds the candidate (on either side: e.g. its candidate went to
                    # the doubtful pass, whose windows this log does not have). It was called «far player not found»
                    # on the far side, which pointed at the far player's detector when it was not that (two Dubai 2020
                    # strokes, medir_lejana_f3set: RF-DETR finds her in 99.7 % of F3Set's far frames)
                    step = "sin_ventana"
                elif not w["passed"]:
                    step = "criba_sin_golpe"
                elif w.get("far_not_found"):
                    step = "lejana_no_encontrada"
                else:
                    f = out.ball_seen(w, t) if out.ball_seen else None
                    step = "bola_no_vista" if f is not None and f < SEEN_NEEDED else "no_confirmado"
                    info["ball_seen"] = None if f is None else round(f, 2)
        res.append({**info, "step": step})
    return res


FALSE_NEAR_S = 0.5            # beyond the tolerance but within this: the same hit, its instant off


def _nearest(x: dict, hers: list[dict], opp: list[dict]) -> dict:
    """The annotated hit nearest a stroke of hers that matched none: seconds to it (+ after) and whose; what found it."""
    best = min(((e["t"] - x["t"], who) for who, ev in (("ella", hers), ("rival", opp)) for e in ev),
               key=lambda d: abs(d[0]), default=None)
    out = {"source": x.get("impact_source")}
    if best is not None:
        out.update(nearest_s=round(float(best[0]), 2), nearest_who=best[1])
    return out


def _false_kinds(rows: list[dict], tol: float) -> dict:
    """The strokes of hers that matched no annotated stroke of hers, by kind: the opponent's hit; one of hers just
    outside the tolerance (its instant off); no annotated hit within FALSE_NEAR_S; and what found them (impact_source)."""
    from collections import Counter
    near = [r for r in rows if not r.get("opponent") and r.get("nearest_who") == "ella"
            and abs(r.get("nearest_s") or 9) <= FALSE_NEAR_S]
    far = [r for r in rows if not r.get("opponent") and r not in near
           and not (r.get("nearest_s") is not None and abs(r["nearest_s"]) <= FALSE_NEAR_S)]
    return {"opponent": sum(bool(r.get("opponent")) for r in rows), "hers_off_instant": len(near),
            "no_hit_near": len(far), "by_source": dict(Counter(str(r.get("source") or "—") for r in rows).most_common(6))}


def _rate(a: int, b: int):
    return None if not b else round(a / b, 3)


def summarize(attr: list[dict], events: list[dict], out_strokes: list[dict], spans: list, tol: float = 0.2,
              runs: list | None = None, point_spans: list | None = None) -> dict:
    """Recall by end, kind and end × kind; the losing step by end and by kind; precision of her strokes
    inside the annotated points; identity of the strokes and of the runs."""
    def rec(rows):
        f = sum(r["step"] == "encontrado" for r in rows)
        d = sum(r["step"] == "encontrado_dudoso" for r in rows)
        return {"gt": len(rows), "found": f, "recall": _rate(f, len(rows)), "found_doubtful": d,
                "recall_any": _rate(f + d, len(rows))}
    s = {"total": rec(attr)}
    s["by_side"] = {k: rec([r for r in attr if r["side"] == k]) for k in SIDES}
    s["by_kind"] = {k: rec([r for r in attr if r["kind"] == k]) for k in KINDS}
    s["by_side_kind"] = {f"{a}/{k}": rec([r for r in attr if r["side"] == a and r["kind"] == k]) for a in SIDES for k in KINDS}
    s["steps"] = {k: sum(r["step"] == k for r in attr) for k in STEPS}
    s["steps_by_side"] = {a: {k: sum(r["step"] == k and r["side"] == a for r in attr) for k in STEPS} for a in SIDES}
    s["steps_by_kind"] = {b: {k: sum(r["step"] == k and r["kind"] == b for r in attr) for k in STEPS} for b in KINDS}
    # precision: her predicted strokes inside the annotated points
    inside = [x for x in out_strokes if any(a - tol <= x["t"] <= b + tol for a, b in spans)]
    hers = [e for e in events if e["who"] == "target"]
    opp = [e for e in events if e["who"] == "opponent"]
    m_her = match_strokes(inside, hers, tol)
    taken = set(m_her.values())
    rest = [x for j, x in enumerate(inside) if j not in taken]
    opp_any = [x for x in rest if any(abs(x["t"] - e["t"]) <= tol for e in opp)]
    s["precision"] = {"predicted_in_points": len(inside), "true": len(taken), "opponent_strokes": len(opp_any),
                      "other": len(rest) - len(opp_any), "precision": _rate(len(taken), len(inside))}
    # 13-11: which ones, so two runs can be compared stroke by stroke (v16 had 4 more than v15 and nothing said where)
    s["false"] = [{"t": round(float(x["t"]), 2), "side": x.get("side"), "stroke": x.get("stroke"),
                   "opponent": any(x is y for y in opp_any), **_nearest(x, hers, opp)} for x in rest]
    # 06-12 (informe_16: 25 «no stroke annotated»): how far each one is from the nearest annotated hit and what found
    # it, so the next fix aims at timing (a hit of hers just outside the tolerance), the opponent or an invented one
    s["false_kinds"] = _false_kinds(s["false"], tol)
    # stroke kind of the found ones (overhead = serve or smash)
    conf = {}
    for r in attr:
        if r["step"] == "encontrado":
            key = f"{r['kind']}->{r.get('pred_stroke')}"
            conf[key] = conf.get(key, 0) + 1
    s["kind_confusion"] = dict(sorted(conf.items()))
    s["by_technique"] = technique_summary(attr)
    s["rally"] = rally_summary(attr)
    s["outcome"] = outcome_summary(attr)
    s["identity"] = identity_summary(attr, runs or [], point_spans or [])
    return s


# A match whose annotations do not line up with its video (03-11): F3Set's AO 2023 quarter-final puts 82 of its 131
# strokes outside every main-camera shot, though the camera is recognised there (request 41, docs/plan_maestro.md P3)
# — its timestamps belong to another upload. Decided from the numbers, never by name: at least half of the annotated
# strokes outside the main camera and almost nothing found. Its recall is reported apart, not mixed in the headline.
MISALIGNED_OUTSIDE = 0.5
MISALIGNED_RECALL = 0.1


def misaligned(sm: dict) -> bool:
    gt = sm["total"]["gt"]
    return bool(gt >= 30 and sm["steps"].get("fuera_de_camara", 0) >= MISALIGNED_OUTSIDE * gt
                and (sm["total"]["recall"] or 0) < MISALIGNED_RECALL)


def identity_summary(attr: list[dict], runs: list[dict], point_spans: list) -> dict:
    """Identity seen from her annotated strokes (run right / wrong / undecided / no run) and from the
    runs that overlap annotated points (each with the truth: is she the near player there?), per cue
    that decided the run (cambios de lado / ropa / conflicto / none)."""
    strokes = {"right": sum(r.get("identity_ok") is True for r in attr),
               "wrong": sum(r.get("identity_ok") is False for r in attr),
               "undecided": sum("identity_ok" in r and r["identity_ok"] is None for r in attr),
               "no_run": sum("identity_ok" not in r for r in attr)}
    strokes["lost_by_identity"] = sum(r["step"] in ("identidad_sin_decidir", "identidad_equivocada") for r in attr)
    by_method = {}
    checked = 0
    for r in runs:
        truth = next((p["near_is_target"] for p in point_spans if p["t0"] < r["t1"] and r["t0"] < p["t1"]), None)
        if truth is None:
            continue
        checked += 1
        m = r.get("method") or "sin decidir"
        d = by_method.setdefault(m, {"runs": 0, "right": 0, "wrong": 0, "undecided": 0, "serve_vote": 0, "return_vote": 0})
        d["runs"] += 1
        d["serve_vote"] += r.get("serve_vote") is not None
        d["return_vote"] += r.get("return_vote") is not None
        if r.get("near_is_target") is None:
            d["undecided"] += 1
        elif r["near_is_target"] == truth:
            d["right"] += 1
        else:
            d["wrong"] += 1
    return {"strokes": strokes, "runs_checked": checked, "runs_by_cue": by_method}


# ---------------------------------------------------------------------------------------------- outputs

WINDOW_RX = re.compile(r"ventana w(\d{9})_(\d+) \((near|far), (\d+) candidatos\): (pasa|descartada sin pose) · (.*)$")
POSE_RX = re.compile(r"ventana w(\d{9})_(\d+): pose ")


def parse_window_log(lines) -> list[dict]:
    """Windows of the fine pass from its log lines (stages._gate_passes): start, duration, end,
    passed or gated and why. A window that passed with no "pose" line after it (far end: the far
    player not found at its start) is marked far_not_found."""
    wins, posed = [], set()
    for ln in lines:
        m = WINDOW_RX.search(ln)
        if m:
            what = m.group(6)
            reason = ("golpe_de_bola" if what.startswith("golpe de bola") else "bola_no_vista" if what.startswith("bola no vista")
                      else "sin_datos_de_bola" if what.startswith("sin datos") else "sin_golpe")
            wins.append({"id": f"w{m.group(1)}_{m.group(2)}", "t0": int(m.group(1)) / 1000, "dur": int(m.group(2)) / 1000,
                         "side": m.group(3), "n": int(m.group(4)), "passed": m.group(5) == "pasa", "reason": reason})
            continue
        m = POSE_RX.search(ln)
        if m:
            posed.add(f"w{m.group(1)}_{m.group(2)}")
    for w in wins:
        if w["passed"] and w["side"] == "far" and w["id"] not in posed:
            w["far_not_found"] = True
    return wins


def replay_runs(d: dict, sk, court: dict, onsets: np.ndarray, score: dict, hits: np.ndarray | None = None) -> list:
    """For each run of stages.near_runs, why st_candidates skips it as a replay (None: live play) — the stage's
    own rule (stages.run_replay_reasons), not a copy of it."""
    from ..stages import near_runs, run_replay_reasons

    return run_replay_reasons(d, sk, list(near_runs(d, sk, court)), court, onsets, score, hits)[0]


def load_outputs(mdir: Path, hand: str = "right", window_log: Path | None = None) -> Outputs:
    """The Outputs of one match folder of the pipeline."""
    from ..skeleton import Skeleton

    rd = lambda n: json.loads((_mf.at(mdir, n)).read_text(encoding="utf-8")) if (_mf.at(mdir, n)).exists() else None
    o = Outputs()
    sc = rd("scenes.json") or {}
    sf = sc.get("fps") or 1
    o.main_shots = [(s["start"] / sf, s["end"] / sf) for s in sc.get("shots", []) if s.get("main_camera")]
    ident = rd("identity.json") or {}
    from ..identity import PICK_FILE, apply_pick
    if ident and (mdir / PICK_FILE).exists():     # the same runs the candidates stage used
        ident, _ = apply_pick(ident, rd(PICK_FILE))
    ifps = ident.get("fps") or 1
    runs = [{**r, "t0": r["start"] / ifps, "t1": r["end"] / ifps} for r in ident.get("runs", [])]
    if (_mf.at(mdir, "players.npz")).exists() and runs:
        with np.load(_mf.at(mdir, "players.npz"), allow_pickle=True) as z:
            d = {k: z[k] for k in z.files}
        audio = rd("audio_onsets.json") or {}
        tracks = audio.get("tracks") or [audio]
        tr = (rd("audio_track.json") or {}).get("track", 0)
        onsets = np.array(tracks[tr].get("t", [])) if tracks and tr < len(tracks) else np.zeros(0)
        spot = rd("spotting.json")
        hits = np.array([e["t"] for e in spot], float) if spot else None
        rep = replay_runs(d, Skeleton("coco17", hand), rd("court.json") or {}, onsets, rd("score.json") or {}, hits)
        if len(rep) == len(runs):
            for r, x in zip(runs, rep):
                r["replay"], r["replay_reason"] = bool(x), x
        else:
            o.notes.append(f"repeticiones: {len(rep)} tramos recalculados frente a {len(runs)} en identity.json")
    o.runs = runs
    o.cands = rd("candidates.json") or []
    # 06-12 (M6): with its classes, to judge each annotated technique (slice, volley, return…) against ours
    # 06-12 (M7): and its outcome, its place in the point and the situation (winner / error, rally length)
    every = rd("strokes.json") or []
    from ..rally_links import link_all
    from ..situations import apply as _situations
    link_all(every, mdir)                       # as report.collect: #176, #244, #224, #198
    for s in every:
        _situations(s, overwrite=False)
    o.strokes = [{"t": s["match_time_s"], "side": s.get("side", "near"), "stroke": s.get("stroke"),
                  "classes": ((s.get("technique") or {}).get("classes")) or {},
                  "outcome": s.get("outcome"), "outcome_by": s.get("outcome_by"), "shot_in_point": s.get("shot_in_point"),
                  "impact_source": s.get("impact_source"),
                  "shots_in_point": s.get("shots_in_point"),
                  "intent": (((s.get("technique") or {}).get("classes")) or {}).get("intent"),
                  "recovery_dy_m": ((s.get("technique") or {}).get("footwork") or {}).get("recovery_dy_m"),
                  "court_y_m": (s.get("court_pos_m") or [None, None])[1]}
                 for s in every]
    o.doubtful = [{"t": s["match_time_s"], "side": s.get("side", "near"), "stroke": s.get("stroke")}
                  for s in rd("strokes_doubtful.json") or []]
    o.errors = [e["t"] for e in rd("strokes_errores.json") or []]
    log = window_log or _mf.at(mdir, "ventanas_fine.log")
    if log.exists():
        o.windows = parse_window_log(log.read_text(encoding="utf-8").splitlines())
    elif o.cands:
        o.notes.append("sin registro de ventanas de la pasada fina (se vuelve a ejecutar fine para tenerlo)")

    def seen(w, t):
        from ..ball import clean_track
        from ..fine_gate import seen_fraction
        f = next(iter(sorted((_mf.at(mdir, "windows")).glob(f"{w['id']}_*_ball.npy"))), None) if (_mf.at(mdir, "windows")).exists() else None
        if f is None:
            return None
        tr = np.load(f)
        if not len(tr):
            return None
        fps = len(tr) / w["dur"]
        width = 1280
        clip = _mf.at(mdir, "windows") / f"{w['id']}.mp4"
        if clip.exists():
            from ..io.video import probe
            width = probe(clip).width
        cl = clean_track(np.asarray(tr, float), width=width)
        return seen_fraction(~np.isnan(cl[:, 0]), int(round((t - w["t0"]) * fps)), fps)
    o.ball_seen = seen
    return o


# --------------------------------------------------------------------------------------------- report

def _pct(x):
    return "—" if x is None else f"{x * 100:.0f} %"


def _valid_lines(res: dict) -> list[str]:
    """The headline without the matches whose annotations do not line up with the video, and each match's recall."""
    L = []
    v, ex = res.get("summary_valid"), res.get("excluded") or []
    if v and ex:
        L += [f"**Sin {', '.join(ex)}** (anotaciones desfasadas con el vídeo: la mitad o más de sus golpes anotados caen "
              f"fuera de la cámara principal, que sí se reconoce): **encontrados {v['total']['found']} de "
              f"{v['total']['gt']} ({_pct(v['total']['recall'])})**; precisión {_pct(v['precision']['precision'])}. "
              f"Cercana {_pct(v['by_side']['near']['recall'])}, lejana {_pct(v['by_side']['far']['recall'])}.", ""]
    pm = res.get("per_match") or []
    if pm:
        L += ["| Partido | recall | precisión | principal pérdida |", "|---|---|---|---|"]
        for m in pm:
            sm = m["summary"]
            worst = max(LOST, key=lambda k: sm["steps"].get(k, 0))
            L.append(f"| {m['match']}{' (desfasado)' if m['match'] in ex else ''} | {sm['total']['found']}/{sm['total']['gt']} "
                     f"({_pct(sm['total']['recall'])}) | {_pct(sm['precision']['precision'])} | "
                     + (f"{STEPS[worst]} ({sm['steps'][worst]})" if sm["steps"].get(worst) else "—") + " |")
        L.append("")
    return L


def to_markdown(res: dict) -> str:
    """The benchmark for a person (Spanish), short: recall by end and kind, where the strokes are lost."""
    s = res["summary"]
    L = ["# Golpes perdidos: recall frente a F3Set", "",
         f"{s['total']['gt']} golpes anotados de {res['player']} en {res['points']} puntos de {len(res['matches'])} partidos "
         f"(tolerancia ±{res['tol_s']} s). **Encontrados {s['total']['found']} ({_pct(s['total']['recall'])})**"
         + (f" y {s['total']['found_doubtful']} más apartados como de identidad dudosa (con ellos "
            f"{_pct(s['total']['recall_any'])})" if s['total'].get('found_doubtful') else "") + "; "
         f"precisión {_pct(s['precision']['precision'])} ({s['precision']['true']} de {s['precision']['predicted_in_points']} "
         f"golpes suyos dentro de los puntos; {s['precision']['opponent_strokes']} eran golpes de la rival).", "",
         ] + _valid_lines(res) + [
         "## Recall por lado y tipo", "", "| | " + " | ".join(KINDS.values()) + " | total |", "|---|" + "---|" * (len(KINDS) + 1)]
    for a, an in SIDES.items():
        cells = [f"{x['found']}/{x['gt']}" for x in (s["by_side_kind"][f"{a}/{k}"] for k in KINDS)]
        L.append(f"| {an} | " + " | ".join(cells) + f" | **{s['by_side'][a]['found']}/{s['by_side'][a]['gt']}** "
                 f"({_pct(s['by_side'][a]['recall'])}) |")
    L += ["", "## Dónde se pierden (primera etapa que falla)", "", "| Etapa | cercana | lejana | total |", "|---|---|---|---|"]
    for k in LOST:
        if s["steps"][k]:
            L.append(f"| {STEPS[k]} | {s['steps_by_side']['near'][k]} | {s['steps_by_side']['far'][k]} | **{s['steps'][k]}** |")
    worst = sorted(((v, k) for k, v in s["steps"].items() if k in LOST and v), reverse=True)
    if worst:
        L += ["", f"Lo que más importa arreglar: **{STEPS[worst[0][1]]}** ({worst[0][0]} golpes perdidos de "
                  f"{s['total']['gt'] - s['total']['found']})."]
    L += ["", "## Por tipo de golpe", "", "| Tipo | recall | etapa principal de pérdida |", "|---|---|---|"]
    for k, kn in KINDS.items():
        st = s["steps_by_kind"][k]
        top = max(LOST, key=lambda x: st[x])
        L.append(f"| {kn} | {s['by_kind'][k]['found']}/{s['by_kind'][k]['gt']} ({_pct(s['by_kind'][k]['recall'])}) | "
                 + (f"{STEPS[top]} ({st[top]})" if st[top] else "—") + " |")
    idn = s["identity"]
    L += ["", "## Identidad", "",
          f"Golpes suyos en un tramo con la identidad bien puesta: {idn['strokes']['right']}; mal puesta: {idn['strokes']['wrong']}; "
          f"sin decidir: {idn['strokes']['undecided']}; sin tramo: {idn['strokes']['no_run']}. "
          f"Perdidos por identidad: {idn['strokes']['lost_by_identity']}.", "",
          f"Tramos de la jugadora cercana dentro de puntos anotados: {idn['runs_checked']}.", "",
          "| Señal que decidió el tramo | tramos | bien | mal | sin decidir | con voto de saque | con voto de resto |",
          "|---|---|---|---|---|---|---|"]
    for m, d in sorted(idn["runs_by_cue"].items()):
        L.append(f"| {m} | {d['runs']} | {d['right']} | {d['wrong']} | {d['undecided']} | {d['serve_vote']} | {d['return_vote']} |")
    for n in res.get("notes", []):
        L.append(f"\n> Nota: {n}")
    L += ["", "Cómo repetirlo: `uv run python scripts/validate_recall.py --root <datasets>` (en el PC: YouTube no deja "
              "descargar desde servidores). Cada arreglo de detección debe subir el recall sin bajar la precisión."]
    bt = s.get("by_technique") or {}
    if bt:
        L += ["", "## Tipo de golpe por técnica anotada (06-12, M6)", "",
              "| Técnica | Anotados | Encontrados | El análisis dice lo mismo | Otros golpes con esa etiqueta |", "|---|---|---|---|---|"]
        for d in bt.values():
            L.append(f"| {d['name']} | {d['gt']} | {d['found']} ({_pct(d['recall'])}) | "
                     + (f"{d['agree']} ({_pct(d['agreement'])}) | {d['false_labels']} |" if d.get("labels") else "sin clasificar | — |"))
    ry, oc = s.get("rally") or {}, s.get("outcome") or {}
    if ry.get("found"):
        L += ["", "## El punto de cada golpe frente a F3Set (06-12, M7)", "",
              f"- Longitud del peloteo (sus golpes en el punto): contada en {ry['counted']} de {ry['found']} encontrados "
              f"({_pct(ry['coverage'])}); exacta {_pct(ry['length_exact'])}, ±1 golpe {_pct(ry['length_within_1'])}; "
              f"su número de golpe exacto {_pct(ry['number_exact'])}"]
    if oc.get("annotated"):
        L.append(f"- Resultado de su golpe: decidido en {oc['known']} de {oc['annotated']} ({_pct(oc['coverage'])}); "
                 f"acuerdo {_pct(oc['agreement'])}; " + ", ".join(
                     f"{c} recall {_pct(d['recall'])} precisión {_pct(d['precision'])}" for c, d in oc["by_class"].items())
                 + f"; forzado o no (error en defensa = forzado): {oc['forced']['agree']} de {oc['forced']['errors']}")
    return "\n".join(L) + "\n"


def filled_court_gaps(mdir: Path):
    """(fps, mask) of the frames that are play only because play_mask fills a short court gap inside a main-camera shot
    (R16, 12-11): the main camera with no court found there, inside a shot where it was found and counted as play.
    None without scenes.json. Validation only: says whether a stroke lost or a false one lies in such a stretch."""
    import json

    import numpy as np

    from .. import match_files as _mf
    from ..stages import play_mask

    f = _mf.at(Path(mdir), "scenes.json")
    if not f.exists():
        return None
    sc = json.loads(f.read_text(encoding="utf-8")) or {"shots": []}
    cf = _mf.at(Path(mdir), "court.json")
    court = json.loads(cf.read_text(encoding="utf-8")) if cf.exists() else None
    play = play_mask(sc, court)
    has = np.zeros(len(play), bool)
    for o in (court or {}).get("shots") or []:
        if o.get("H") is not None:
            has[o["start"]:o["end"]] = True
    return float(sc.get("fps") or 10.0), play & ~has


def in_filled_gap(gaps, t: float, tol: float = 0.2) -> bool | None:
    """Whether time t (s) lies within tol of a filled court gap (filled_court_gaps); None when unknown."""
    if gaps is None:
        return None
    fps, m = gaps
    a, b = max(0, int((t - tol) * fps)), int((t + tol) * fps) + 1
    return bool(m[a:b].any()) if a < len(m) else False
