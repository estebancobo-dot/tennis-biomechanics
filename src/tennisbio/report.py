"""HTML report: all matches of one player and one stroke type, in one offline page.

Layout and interaction come from the approved mockup (docs/maqueta-informe.html), whose data
generator is replaced by the real strokes. Per-stroke frame series go to small .js files loaded
on demand (works from file://), and the stage shows the real window video with the skeleton.

    tennisbio report            → <output>/informe/index.html
"""
import json
import math
import os
import shutil
import subprocess

import numpy as np
import time
from dataclasses import asdict
from pathlib import Path

from . import layout as _layout
from . import match_files as _mf
from .catalog import Match
from .pipeline import total_seconds
from .faults import fault


def opponent_profile(match):
    from .stages import opponent_profile as op
    return op(match)

TEMPLATE = Path(__file__).with_name("report_template.html")

# report key → (group, name, subtitle, unit, decimals, provisional noise, reliability 1-3, source)
METRICS = {
    "xf": ("body", "X-factor", "separación hombros–cadera, armado", "°", 1, 3.4, 2, "x_factor_deg"),
    "sh": ("body", "Rotación de hombros", "armado", "°", 0, 6, 2, "shoulder_turn_loaded_deg"),
    "xf3d": ("body", "X-factor 3D", "estimación monocular (RTMW3D), armado", "°", 0, 6, 2, "x_factor_3d_deg"),
    "sh3d": ("body", "Rotación de hombros 3D", "estimación monocular, armado · 0 = de cara a la red", "°", 0, 8, 2, "shoulder_turn_3d_deg"),
    "knee": ("body", "Descenso de cadera", "% de altura, espera → armado", "%", 1, 1.4, 2, "hip_drop_pct"),
    "elbow": ("body", "Codo en el impacto", "hombro–codo–muñeca", "°", 0, 7, 2, "elbow_impact_deg"),
    "offArm": ("body", "Brazo no dominante en el armado", "ángulo del codo (180 = extendido)", "°", 0, 10, 2, "non_arm_extension_loaded_deg"),
    "elbowNon": ("body", "Codo no dominante en el impacto", "revés a dos manos: segundo brazo", "°", 0, 8, 2, "non_elbow_impact_deg"),
    "lat": ("body", "Impacto lateral", "% de altura desde la cadera", "%", 1, 3.5, 3, "contact_lateral_pct"),
    "contactH": ("body", "Altura del impacto", "% de su altura sobre el suelo", "%", 0, 4, 3, "contact_height_pct"),
    "head": ("body", "Estabilidad de la cabeza", "desplazamiento ±50 ms del impacto", "cm", 1, 1, 2, "head_motion_impact_cm"),
    "finishH": ("body", "Altura de la terminación", "muñeca, % de altura sobre la cadera", "%", 0, 5, 3, "finish_wrist_height_pct"),
    "rHead": ("racket", "Altura de la cabeza en el armado", "cm por encima de la muñeca", "cm", 0, 6, 3, None),
    "rDrop": ("racket", "Caída de la raqueta", "cm por debajo de la muñeca al iniciar la aceleración", "cm", 0, 6, 2, None),
    "rElevImp": ("racket", "Inclinación en el impacto", "° de la raqueta sobre la horizontal", "°", 0, 8, 1, None),
    "rFaceArm": ("racket", "Cara en el armado", "° de cierre (+ cuerdas al suelo, − al cielo)", "°", 0, 10, 2, None),
    "rFaceImp": ("racket", "Cara en el impacto", "° de cierre · estimada (desenfoque)", "°", 0, 12, 1, None),
    "rFaceFin": ("racket", "Cara en la terminación", "° de cierre", "°", 0, 10, 2, None),
    "rYawImp": ("racket", "Dirección de la cara en el impacto", "° (0 = a la red, + hacia su lado dominante)", "°", 0, 12, 1, None),
    "trophyKnee": ("body", "Flexión en el trofeo", "saque: descenso de cadera, % de altura", "%", 1, 1.5, 2, "serve_knee_bend_hip_drop_pct"),
    "trophyTilt": ("body", "Inclinación de hombros en el trofeo", "saque: + hombro del brazo de lanzamiento más alto", "°", 0, 5, 3, "serve_shoulder_tilt_trophy_deg"),
    "toss": ("body", "Brazo de lanzamiento", "saque: altura de la mano en el trofeo, % de altura", "%", 0, 4, 3, "serve_toss_arm_height_pct"),
    "landing": ("feet", "Aterrizaje", "saque: m dentro de la pista tras el impacto", "m", 2, 0.15, 3, None),
    # #198 (06-12): her routine between points, from the cheap pass's hits (rally_links.time_before_serve)
    "pause": ("feet", "Tiempo entre puntos", "saque: s del último golpe del punto anterior a su primer saque", "s", 1, 0.5, 2,
              "time_before_serve_s"),
    "shotDepth": ("feet", "Profundidad de su golpe", "m desde la línea de fondo rival al bote (− = larga)", "m", 1, 0.3, 3, None),
    "ballKmh": ("feet", "Velocidad media de su bola", "km/h en horizontal, del impacto al bote (no la de salida)", "km/h", 0, 5, 2, None),
    "shotQ": ("feet", "Calidad del golpe (indicador propio)", "0-100: profundidad, anchura y velocidad media", "", 0, 6, 2, None),
    "split": ("feet", "Split step", "aterrizaje, ms tras el golpe del rival", "ms", 0, 30, 2, None),
    "base": ("feet", "Base (% de altura)", "% de altura, armado", "%", 0, 4.5, 3, "base_width_loaded_pct"),
    "baseM": ("feet", "Anchura de la base", "metros en la pista, impacto", "m", 2, 0.08, 3, None),
    "disp": ("feet", "Desplazamiento", "m desde el golpe del rival", "m", 1, 0.3, 3, None),
    "recov": ("feet", "Recuperación", "s del impacto al primer paso", "s", 2, 0.15, 2, None),
}
# report metric → the measure whose reliability judges it (tennisbio.reliability, «Fiabilidad»): a metric
# whose measure is noise or bias is never a value, a difference or a finding on any screen (requirement 3)
REL_KEY = {"xf": "loaded.x_factor", "sh": "loaded.shoulder_turn", "elbow": "impact.elbow_dom", "offArm": "loaded.elbow_non",
           "lat": "impact.wrist_dom_lateral", "head": "stroke.head_motion_cm", "rFaceArm": "loaded.face_tilt",
           "rFaceImp": "impact.face_tilt", "rFaceFin": "finish.face_tilt", "knee": "stroke.hip_drop_cm"}
NET_Y = 11.885
# metrics that stay reliable when she is at the far end (small, facing the camera)
FAR_OK = {"contactH", "disp", "shotDepth", "landing", "ballKmh", "shotQ", "pause"}
# estimates, not measurements (the racket is blurred at contact): shown, never used as findings
ESTIMATED = {"rFaceImp", "rYawImp"}


def _num(v):
    return None if v is None else float(v)


def _score_fields(sc: dict | None) -> dict:
    """set / game / score text / pressure from the scoreboard reading at the stroke (or None)."""
    if not sc:
        return {"set": None, "game": None, "score": None, "pressure": None}
    g = sc.get("games") or [[0, 0]]
    pts = sc.get("points") or [None, None]
    games = f"{g[-1][0]}-{g[-1][1]}"
    points = "-".join(p or "0" for p in pts) if any(pts) else ""
    return {"set": sc.get("set"), "game": sum(g[-1]) + 1, "score": f"{games} {points}".strip() + (f" · {sc['banner'].lower()}" if sc.get("banner") else ""),
            "pressure": bool(sc.get("pressure"))}


def stroke_record(s: dict, match_idx: int, match: Match, duration_s: float, idx: int, hand: str | None = None) -> dict:
    """One stroke in the report's schema (see the mockup's STROKES). hand: of the analysed player
    (the opponent's when the rows are hers)."""
    from .situations import near_net
    hand = hand or match.player.hand
    m, ph, rk = s.get("metrics", {}), s.get("phases", {}), s.get("racket", {})
    t_av = _num(m.get("time_available_s"))
    pos = s.get("court_pos_m")
    # left-handers are mirrored so that "+x" is always the forehand side (comparable players)
    x = None if pos is None else (-pos[0] if hand == "left" else pos[0])
    y = None if pos is None else NET_Y - pos[1]                # distance from the net, as in the mockup
    ch = _num(m.get("contact_height_pct"))
    height = None if ch is None else "baja" if ch < 40 else "alta" if ch > 75 else "media"
    disp = _num(s.get("displacement_m"))
    bounce = s.get("bounce_court_m")
    bounce_depth = None if bounce is None else round(bounce[1], 2)      # m in front of her baseline
    # short ball: bounce more than 4.5 m inside the court when known (else: hit from inside the court)
    short_ball = (bounce_depth > 4.5) if bounce_depth is not None else (y is not None and y < 10.6)
    fast, wide, short = (t_av is not None and t_av < 1.15), (disp is not None and disp > 2.6), short_ball
    # one calculation per concept: the stroke's classes (the ones «Cópiala» filters by) decide fast, high
    # and wide whenever they exist; the thresholds above only when the class is missing
    cls = (s.get("technique") or {}).get("classes") or {}
    if cls.get("ball_speed"):
        fast = cls["ball_speed"] in ("rápida", "muy rápida")
    if cls.get("ball_height"):
        height = "baja" if cls["ball_height"] == "rodilla" else "alta" if cls["ball_height"] in ("pecho-hombro", "por encima del hombro") else "media"
    if cls.get("width"):
        wide = cls["width"] == "muy abierta"
    vals = {k: (_num(m.get(src)) if src else None) for k, (*_, src) in METRICS.items()}
    vals["rHead"] = _num((rk.get("loaded") or {}).get("head_above_wrist_cm"))
    acc = _num((rk.get("acceleration") or {}).get("head_above_wrist_cm"))
    vals["rDrop"] = None if acc is None else -acc
    vals["rElevImp"] = _num((rk.get("impact") or {}).get("elevation_deg"))
    face = s.get("face") or {}
    for key, ph_name, field in (("rFaceArm", "loaded", "tilt_deg"), ("rFaceImp", "impact", "tilt_deg"),
                                ("rFaceFin", "finish", "tilt_deg"), ("rYawImp", "impact", "yaw_deg")):
        vals[key] = _num((face.get(ph_name) or {}).get(field))
    ready = ph.get("ready") or {}
    if ready.get("method") == "split_step_landing" and t_av is not None and ready.get("t_rel") is not None:
        vals["split"] = round((ready["t_rel"] + t_av) * 1000)
    vals["baseM"] = _num(s.get("stance_width_m"))
    vals["disp"] = disp
    vals["landing"] = _num(s.get("landing_inside_m"))
    vals["shotDepth"] = _num(s.get("shot_depth_m"))
    vals["ballKmh"] = _num(s.get("ball_speed_avg_kmh"))
    vals["shotQ"] = _num(s.get("shot_quality_proxy"))
    vals["recov"] = _num((ph.get("recovery") or {}).get("t_rel")) if (ph.get("recovery") or {}).get("method") == "first_step" else None
    far = s.get("side") == "far"
    if far:
        vals = {k: (v if k in FAR_OK else None) for k, v in vals.items()}
    chain = s.get("chain") or {}
    confs = [p.get("confidence", 0) for p in ph.values()]
    quality = max(0.05, min(0.99, (sum(confs) / len(confs) if confs else 0.5) - 0.08 * len(doubts(s.get("review")))))
    sit = {"neutra": not (fast or wide or short) and height == "media" and t_av is not None,
           "abierta": wide, "rapida": fast, "baja": height == "baja", "corta": short}
    t = float(s.get("match_time_s", 0))
    return {
        # stable id: the match and the instant of the impact (a re-run that adds a stroke elsewhere keeps it)
        "id": s.get("stroke_id") or f"{match.id}-{int(round(t * 100)):07d}", "idx": 0, "match": match_idx,
        "frac": t / duration_s if duration_s else None,
        **_score_fields(s.get("score")),
        "finishType": None if far else ((s.get("technique") or {}).get("classes") or {}).get("finish"),
        "movement": None if far else ((s.get("technique") or {}).get("classes") or {}).get("movement"),
        # out = error (from where it bounced); otherwise unknown until the point is followed further
        "outcome": {"out": "error", "net": "error", "winner": "ganador", "rally": "sigue"}.get(
            s.get("outcome") or ("out" if s.get("shot_in") is False else "")),
        "outcomeDetail": s.get("outcome") or ("out" if s.get("shot_in") is False else None),
        "shotInPoint": s.get("shot_in_point"), "shotsInPoint": s.get("shots_in_point"),
        "shotIn": s.get("shot_in"), "shotDir": s.get("shot_direction"), "shotSide": s.get("shot_side"),
        "shotX": None if not s.get("shot_bounce_m") else (-s["shot_bounce_m"][0] if hand == "left" else s["shot_bounce_m"][0]),
        "shotY": None if not s.get("shot_bounce_m") else s["shot_bounce_m"][1],
        "tAvail": t_av, "bounceDepth": bounce_depth,
        "bounceX": None if bounce is None else (-bounce[0] if hand == "left" else bounce[0]),
        "bounceToImpact": _num(m.get("bounce_to_impact_s")), "disp": disp, "height": height, "x": x, "y": y, "fast": fast, "wide": wide, "short": short,
        "stance": None if far else s.get("stance"), "stanceAngle": None if far else s.get("stance_angle_deg"),
        "chainOK": None if far else chain.get("proximal_to_distal"), "chainPeaks": None if far else chain.get("peaks_s"),
        "quality": round(quality * (0.6 if far else 1.0), 3), "side": "far" if far else "near", "review": doubts(s.get("review")), "notes": measure_notes(s.get("review")), "source": s.get("impact_source"),
        "m": vals, "vt": t, "sit": sit,
        "phases": {k: v.get("t_rel") for k, v in ph.items()},
        # heights through the stroke and the ball moments (s from contact): near side only
        "curves": None if far else (s.get("technique") or {}).get("curves"),
        "ballT": None if far else {k: -v["t_to_contact"] for k, v in ((s.get("technique") or {}).get("phases") or {}).items()
                                   if k.startswith("ball_") and isinstance(v, dict) and v.get("t_to_contact") is not None},
        "ballMoments": None if far else ball_moments(s),
        "body": None if far else body_view(s),
        "feet": None if far else feet_record(s),
        "shotType": None if far else ((s.get("technique") or {}).get("classes") or {}).get("shot_type"),
        "ballPhase": None if far else ((s.get("technique") or {}).get("classes") or {}).get("ball_phase"),
        "contactType": ((s.get("technique") or {}).get("classes") or {}).get("contact_type"),
        # the situations the user named (situations.py): angled shot, short ball near the net
        "shotAngle": ((s.get("technique") or {}).get("classes") or {}).get("shot_angle"),
        "netBall": ((s.get("technique") or {}).get("classes") or {}).get("net_ball"),
        "nearNet": near_net(pos),
        "surface": s.get("surface"),
        "face": {k: (v or {}).get("points_to") for k, v in face.items()},
        "video": None, "vImpact": s.get("window_impact_s"), "series": None,
    }


FEET_KEYS = ("steps_reliable", "steps", "split_takeoff_vs_opp_s", "split_landing_vs_opp_s", "speed_pre_split_mps", "speed_post_split_mps",
             "first_step_s", "first_step_type", "first_step_right_way", "first_step_length_m", "approach_steps", "approach_pattern",
             "path_m", "peak_speed_mps", "direction_changes", "move_direction", "approach_speed_mps", "adjustment_steps",
             "last_step_length_m", "braking_step", "airborne_at_impact", "one_foot_at_impact", "feet_at_impact", "sliding_at_impact",
             "weight_loaded_to_non", "rear_leg_step_after", "kick_back", "step_in", "drag_foot", "back_heel_lift", "back_heel_lift_s", "recovery_steps", "recovery_pattern", "recovery_first_step",
             "recovery_start_s", "recovery_to_centre_m", "recovery_dx_m", "recovery_dy_m", "off_centre_at_opp_hit_m",
             "split_again_vs_opp_s", "split_again_after_impact_s",
             "moving_at_opp_hit_mps", "feet_still_share", "movement")


# her timing from the opponent's hit to the recovery (27-10, the user: «footwork, timing y cadena cinética»):
# each moment in s from contact; the chain's peaks in the same ruler
RHYTHM_EVENTS = (("opp", "Golpe de la rival"), ("ready", "Aterriza del split step"), ("takeback", "Empieza a preparar"),
                 ("loaded", "Armado completo"), ("acceleration", "Empieza a acelerar"), ("impact", "Impacto"),
                 ("finish", "Terminación"), ("recovery", "Primer paso de vuelta"))
CHAIN_NAMES = (("pelvis", "Cadera"), ("trunk", "Tronco"), ("arm", "Brazo"))


def rhythm(raw: list[dict]) -> dict:
    """Median (p25-p75) time of each moment of her stroke and of each peak of the kinetic chain, in s from
    contact, over her near strokes; a moment needs 10 strokes. Nothing is shown from fewer."""
    near = [s for s in raw if s.get("side", "near") != "far"]

    def stat(vals):
        v = [float(x) for x in vals if isinstance(x, (int, float)) and math.isfinite(x)]
        if len(v) < 10:
            return None
        q = np.percentile(v, [25, 50, 75])
        return {"p25": round(float(q[0]), 3), "median": round(float(q[1]), 3), "p75": round(float(q[2]), 3), "n": len(v)}

    ev = []
    for k, label in RHYTHM_EVENTS:
        if k == "opp":
            vals = [-(s.get("metrics") or {}).get("time_available_s") for s in near
                    if isinstance((s.get("metrics") or {}).get("time_available_s"), (int, float))]
        elif k == "ready":
            vals = [((s.get("phases") or {}).get("ready") or {}).get("t_rel") for s in near
                    if ((s.get("phases") or {}).get("ready") or {}).get("method") == "split_step_landing"]
        else:
            vals = [((s.get("phases") or {}).get(k) or {}).get("t_rel") for s in near]
        st = stat(vals)
        if st:
            ev.append({"k": k, "label": label, **st})
    chain = []
    for k, label in CHAIN_NAMES:
        st = stat([((s.get("chain") or {}).get("peaks_s") or {}).get(k) for s in near
                   if (s.get("chain") or {}).get("version", 1) >= 2])
        if st:
            chain.append({"k": k, "label": label, **st})
    in_order = [(s.get("chain") or {}).get("proximal_to_distal") for s in near if (s.get("chain") or {}).get("version", 1) >= 2]
    in_order = [x for x in in_order if x is not None]
    return {"events": ev, "chain": chain, "n": len(near),
            "chain_in_order": round(100 * sum(in_order) / len(in_order)) if len(in_order) >= 10 else None}


def feet_record(s: dict) -> dict:
    """Her footwork in this stroke, for the stroke screen: from the split step to the recovery."""
    fw = (s.get("technique") or {}).get("footwork") or {}
    out = {k: fw.get(k) for k in FEET_KEYS if fw.get(k) is not None}
    rd = (s.get("phases") or {}).get("ready") or {}
    out["split"] = rd.get("method") == "split_step_landing"
    cls = (s.get("technique") or {}).get("classes") or {}
    out["around_ball"] = bool(cls.get("around_ball"))
    out["stance_role"] = cls.get("stance_role")
    return out


PHASE_DOING = {"ready": "en la espera", "takeback": "empezando a preparar", "loaded": "con el armado completo",
               "acceleration": "acelerando hacia la bola", "impact": "golpeando", "extension": "extendiendo el brazo",
               "finish": "terminando", "recovery": "recuperando"}


def run_info(matches, out_root: Path) -> dict:
    """Where the strokes of this page come from (screen «Datos del análisis»): analysis and video time from
    each match's manifest, and the last automatic audit and review when they exist (previous run)."""
    info, secs, vid = {}, 0.0, 0.0
    for m in matches:
        f = _mf.at(_layout.dir_of(out_root, m), "manifest.json")
        if f.exists():
            man = json.loads(f.read_text(encoding="utf-8"))
            secs += total_seconds(man)          # stages run at the same time count once
            vid += ((man.get("probe") or {}).get("summary") or {}).get("duration_min") or 0
    if secs:
        info.update(analysis_min=round(secs / 60, 1), video_min=round(vid, 1))
    a = out_root / "auditoria" / "auditoria.json"
    if a.exists():
        try:
            items = json.loads(a.read_text(encoding="utf-8")).get("items", [])
            c = lambda st: sum(i.get("status") == st for i in items)
            info["audit"] = {"ok": c("ok"), "falta": c("falta"), "pocos": c("pocos datos"), "aviso": c("aviso"),
                             "date": time.strftime("%Y-%m-%d %H:%M", time.localtime(a.stat().st_mtime))}
        except (ValueError, OSError) as e:
            fault("lectura.opcional_danada", str(a), exc=e)
    for r in (out_root / "revision_automatica.md", out_root.parent / "revision_automatica.md"):
        if r.exists():
            info["review"] = r.read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
            break
    return info


def body_view(s: dict) -> dict:
    """The measures the stroke page draws on its frames: lowering and rising, the base, the trunk at the finish."""
    tech = s.get("technique") or {}
    st, ph, cl = tech.get("stroke") or {}, tech.get("phases") or {}, tech.get("classes") or {}
    return {"tLow": st.get("t_hip_lowest"), "tHigh": st.get("t_hip_highest"), "drop": st.get("hip_drop_cm"),
            "rise": st.get("hip_rise_after_cm"), "dropPct": st.get("hip_drop_pct"), "risePct": st.get("hip_rise_after_pct"),
            "base": {p: (ph.get(p) or {}).get("base_court_m") for p in ("loaded", "impact", "finish")},
            "feetMove": st.get("feet_move_m"), "trunk": cl.get("finish_trunk"), "tTrunk": st.get("t_trunk_finish"),
            "trunkRatio": (ph.get("finish") or {}).get("shoulder_width_ratio")}


def ball_moments(s: dict) -> list[dict]:
    """What she is doing at each moment of the ball of this stroke: the opponent's hit, the ball over
    the net, its bounce, the top of its bounce and her contact. One stroke, no statistics: shown
    whatever the number of strokes (an observation of this stroke, not a conclusion)."""
    from .explain import fmt

    tech = s.get("technique") or {}
    tp, of = tech.get("phases") or {}, tech.get("ball_phase_of_stroke") or {}
    ph = {k: (v or {}).get("t_rel") for k, v in (s.get("phases") or {}).items() if isinstance(v, dict)}

    def doing_at(t):
        order = [(k, v) for k, v in ph.items() if v is not None and k in PHASE_DOING]
        before = [k for k, v in sorted(order, key=lambda x: x[1]) if v <= t + 1e-6]
        return PHASE_DOING.get(before[-1] if before else "ready")

    def body(d):
        out = []
        if d.get("shoulder_turn") is not None:
            out.append(f"hombros girados {fmt(d['shoulder_turn'])}°")
        if d.get("hip_height") is not None:
            out.append(f"cadera al {fmt(d['hip_height'])} % de su altura")
        r = d.get("racket_head_vs_wrist")
        if r is not None:
            out.append("raqueta por encima de la mano" if r > 3 else "raqueta por debajo de la mano" if r < -3 else "raqueta a la altura de la mano")
        if d.get("face_points_to"):
            out.append(f"cuerdas hacia {d['face_points_to']}")
        return out

    out = []
    ta = (s.get("metrics") or {}).get("time_available_s")
    if ta:
        txt = f"Ella está {doing_at(-ta)}"
        rd = (s.get("phases") or {}).get("ready") or {}
        if rd.get("method") == "split_step_landing" and rd.get("t_rel") is not None and abs(rd["t_rel"] + ta) < 0.15:
            txt += ", cayendo del split step"
        out.append({"k": "opp", "t": round(-ta, 3), "title": "Golpea la rival", "text": txt + "."})
    names = {"ball_net": "La bola cruza la red", "ball_bounce": "La bola bota", "ball_top": "La bola, en lo más alto"}
    for k, title in names.items():
        d = tp.get(k)
        if not d or d.get("t_to_contact") is None:
            continue
        doing = PHASE_DOING.get(of.get(k), doing_at(-d["t_to_contact"]))
        parts = body(d)
        out.append({"k": k, "t": round(-d["t_to_contact"], 3), "title": title,
                    "text": f"Ella está {doing}" + (": " + ", ".join(parts) if parts else "") + "."})
    tn, tb = (tp.get("ball_net") or {}).get("t_to_contact"), (tp.get("ball_bounce") or {}).get("t_to_contact")
    if tn is not None and tb is not None and tn > tb:
        tf = -(tn + tb) / 2
        out.append({"k": "ball_fall", "t": round(tf, 3), "title": "La bola cae (entre la red y el bote)",
                    "text": f"Ella está {doing_at(tf)}."})
    d = tp.get("impact") or {}
    cls = tech.get("classes") or {}
    parts = [x for x in (cls.get("ball_phase"), f"apoyo {s['stance']}" if s.get("stance") else None,
                         f"mano {fmt(abs(d['wrist_dom_vs_hip']))} % de su altura {'por encima' if d['wrist_dom_vs_hip'] > 0 else 'por debajo'} de la cadera"
                         if d.get("wrist_dom_vs_hip") is not None else None) if x]
    out.append({"k": "impact", "t": 0.0, "title": "Su impacto", "text": "Golpea" + (": " + ", ".join(parts) if parts else "") + "."})
    return sorted(out, key=lambda m: m["t"])


# metric → (series group, series key, phase used by the metric)
SERIES_NOISE = {"elbow": ("ang", "Codo", "impact"), "xf": ("ang", "X-factor", "loaded"),
                "rFaceArm": ("face", "tilt", "loaded"), "rFaceImp": ("face", "tilt", "impact"),
                "rFaceFin": ("face", "tilt", "finish")}


def frame_noise(x, k: int, half=6) -> float | None:
    """Frame-to-frame jitter of a per-frame series around frame k from the second difference
    (x[t-1] - 2x[t] + x[t+1] has variance 6σ² for white noise): robust σ = 1.4826·median|Δ²| / √6.

    The keypoints are already smoothed (kinematics.clean), so this is a LOWER bound of the
    measurement noise; the stroke-to-stroke noise also includes phase timing. The report keeps
    the larger of this and the provisional value until it is measured on equivalent strokes."""
    vals = []
    for t in range(max(1, k - half), min(len(x) - 1, k + half + 1)):
        a, b, c = x[t - 1], x[t], x[t + 1]
        if None not in (a, b, c):
            vals.append(abs(a - 2 * b + c))
    return None if len(vals) < 3 else 1.4826 * float(np.median(vals)) / np.sqrt(6)


def noise_from_series(series_files: list[tuple[Path, dict]]) -> dict:
    """Median over strokes of the frame-to-frame noise of each metric that has a per-frame series."""
    per = {k: [] for k in SERIES_NOISE}
    for path, phases in series_files:
        ser = json.loads(path.read_text(encoding="utf-8"))
        for key, (grp, name, phase) in SERIES_NOISE.items():
            f = (phases.get(phase) or {}).get("frame")
            src = ser.get(grp) or {}
            x = src.get(name)
            if f is None or x is None:
                continue
            k = f - (src.get("first", ser["first"]) if grp == "face" else ser["first"])
            n = frame_noise(x, k)
            if n is not None:
                per[key].append(n)
    return {k: round(float(np.median(v)), 2) for k, v in per.items() if len(v) >= 3}


def _equivalent_pairs(strokes: list[dict], min_strokes=20, neutral_only=True) -> tuple[list[dict], np.ndarray]:
    """The strokes (the neutral-ball ones by default) and, for each, the index of its most similar one (time available,
    contact height, court position, standardised); ([], []) with fewer than `min_strokes`."""
    pool = [s for s in strokes if (s.get("sit") or {}).get("neutra") or not neutral_only]
    if len(pool) < min_strokes:
        return [], np.array([], int)
    F = np.array([[np.nan if v is None else float(v) for v in (s.get("tAvail"), (s.get("m") or {}).get("contactH"),
                                                               s.get("x"), s.get("y"))] for s in pool])
    F = (F - np.nanmean(F, 0)) / (np.nanstd(F, 0) + 1e-9)
    F = np.nan_to_num(F)
    from scipy.spatial import cKDTree      # nearest neighbour without an n×n matrix (thousands of strokes)

    _, idx = cKDTree(F).query(F, k=2)
    return pool, np.where(idx[:, 0] == np.arange(len(F)), idx[:, 1], idx[:, 0])     # itself, unless duplicated


def pairs_check(rel: dict, strokes: list[dict], min_strokes=20) -> list[str]:
    """05-12 (M1-M4): the second test for a measure «no comprobable» by the phases' instants (steps, path, durations…):
    on her equivalent strokes (each with its most similar one, as noise_from_pairs) the spread of their differences /
    √2 is an upper bound of its noise (it holds real variation too). At most half its spread between all her strokes:
    «fiable» by this test, said as such; otherwise it stays «no comprobable». In place on `rel`; returns the measures
    it judged reliable. strokes: the report's strokes (their «lv» values)."""
    near = [s for s in strokes if s.get("side") != "far"]
    # 05-12 (informe_11: too few neutral-ball strokes, nothing judged): every near stroke; the pairing itself matches the
    # time available, the contact height and the court position
    pool, nn = _equivalent_pairs(near, min_strokes, neutral_only=False)
    judged = []
    for k, r in rel.items():
        if r.get("verdict") != "no comprobable" or not len(pool):
            continue
        val = lambda s: (s.get("lv") or {}).get(k)
        d = [val(pool[i]) - val(pool[j]) for i, j in enumerate(nn)
             if isinstance(val(pool[i]), (int, float)) and isinstance(val(pool[j]), (int, float))
             and not isinstance(val(pool[i]), bool) and not isinstance(val(pool[j]), bool)]
        v = [val(s) for s in near if isinstance(val(s), (int, float)) and not isinstance(val(s), bool)]
        if len(d) < min_strokes // 2 or len(v) < min_strokes:
            continue
        q1, q3 = np.percentile(v, [25, 75])
        spread = float(q3 - q1) / 1.349
        noise = 1.4826 * float(np.median(np.abs(d))) / np.sqrt(2)
        r.update(pairs_noise=round(noise, 2), pairs_spread=round(spread, 2), pairs_n=len(d))
        if spread > 0 and noise <= 0.5 * spread:
            r.update(verdict="fiable", method="golpes equivalentes")
            judged.append(k)
    return judged


def noise_from_pairs(strokes: list[dict], min_strokes=20) -> dict:
    """Upper bound of the measurement noise: for neutral-ball strokes, pair each one with the most
    similar stroke (time available, contact height, court position, standardised) and take the
    robust spread of their differences / √2. It also contains real technique variation, so it
    over-estimates the noise — a conservative threshold for "real difference"."""
    pool, nn = _equivalent_pairs(strokes, min_strokes)
    if not pool:
        return {}
    out = {}
    for k in METRICS:
        diffs = [pool[i]["m"].get(k) - pool[j]["m"].get(k) for i, j in enumerate(nn)
                 if pool[i]["m"].get(k) is not None and pool[j]["m"].get(k) is not None]
        if len(diffs) >= min_strokes // 2:
            out[k] = round(1.4826 * float(np.median(np.abs(diffs))) / np.sqrt(2), 2)
    return out


# A doubt is about the stroke itself (instant, the phases of the swing, stroke type). A racket not seen when loaded or an
# impossible value thrown away only means that measure is missing: the stroke is fine and its other
# measures stand, so it is a note on that measure, not a doubtful stroke.
# The same for the waiting and the recovery phases: when they are not found only their own measures are
# missing; the stroke (preparation to finish) is fine.
_MEASURE_NOTES = ("racket_not_seen_when_loaded", "impossible:", "phase:ready", "phase:recovery")


def doubts(flags) -> list:
    return [f for f in (flags or []) if not f.startswith(_MEASURE_NOTES)]


def measure_notes(flags) -> list:
    return [f for f in (flags or []) if f.startswith(_MEASURE_NOTES)]


def camera_gate(rel: dict, rows: list[tuple], keys: set[str]) -> list[str]:
    """05-12 (M1-M4: «sin depender de la cámara»): a measure whose stroke-to-stroke spread the camera explains (10 % or
    more, above chance; tennisbio.camera_share, the audit's own test) is marked «cámara» in `rel` (in place): shown with
    the warning, never a target nor a difference (requirement 3). rows: (match, homography, raw stroke). Returns the
    measures marked."""
    from .audit import stroke_values
    from .camera_share import camera_of, shares
    cams = []
    for m, H, s in rows:
        cam = camera_of(H, (s.get("height_scale") or {}).get("px"), s.get("camera_pitch_deg")) if H is not None else None
        if cam:
            v = stroke_values(s)
            cams.append((m, cam, {k: v[k] for k in keys if k in v}))
    marked = []
    for e in shares(cams):
        r = rel.get(e["measure"])
        if e["camera_dependent"] and r and r.get("verdict") in ("fiable", "dudosa", "no comprobable"):
            r.update(verdict="cámara", camera=round(e["share"], 2), chance=round(e["chance"], 2))
            marked.append(e["measure"])
    return marked


def collect(matches: list[Match], out_root: Path, stroke="forehand", player_id: str | None = None) -> dict:
    """player_id: the match's player (strokes.json) or its opponent (strokes_opponent.json, when
    matches.yaml gives opponent_id); default: each match's player."""
    ms, strokes, review, raw = [], [], 0, []
    for mi, match in enumerate(matches):
        d = _layout.dir_of(out_root, match)
        is_opp = player_id is not None and player_id != match.player.id
        f = _mf.at(d, "strokes_opponent.json" if is_opp else "strokes.json")
        if not f.exists():
            continue
        dur = json.loads((_mf.at(d, "probe.json")).read_text(encoding="utf-8")).get("duration", 0) if (_mf.at(d, "probe.json")).exists() else 0
        every = json.loads(f.read_text(encoding="utf-8"))
        from .rally_links import link_all
        link_all(every, d)                         # #176, #244, #224: links between the strokes of the same point
        rows = [s for s in every if s.get("stroke") == stroke]
        from .face_evidence import hide_unreliable_faces   # R50: no face without the 3D hand (analyses before the fix)
        from .read_limits import hide_impossible           # 28-11: a base wider than any person (a misplaced foot)
        for s in rows:
            hide_unreliable_faces(s)
            hide_impossible(s)
        from .situations import apply as _situations
        for s in rows:                    # strokes analysed before the situations existed: added, never overwritten
            _situations(s, overwrite=False)
        for k, s in enumerate(rows):
            r = stroke_record(s, len(ms), match, dur, k, opponent_profile(match).hand if is_opp else match.player.hand)
            r["idx"] = len(strokes)
            # the folder of the strokes (windows/ and series/ are beside them: golpes/<jugadora>/ in the library)
            r["_dir"], r["_window"], r["_series"] = str(f.parent), s.get("window"), s.get("series")
            from .views import stroke_key
            r["_key"] = None if is_opp else stroke_key(s)      # her replays and other cameras (#218): view_clips.json
            r["_phases"] = s.get("phases", {})
            strokes.append(r)
            review += bool(r["review"])
            raw.append({**s, "match_id": match.id, "stroke_id": r["id"]})
        found = json.loads((_mf.at(d, "score.json")).read_text(encoding="utf-8")).get("opponent") if (_mf.at(d, "score.json")).exists() else None
        rival = match.player.name if is_opp else (match.opponent or found or "—")
        ms.append({"id": match.id, "rival": rival, "surf": match.surface or next((s["surface"] for s in rows if s.get("surface")), "—"),
                   "round": match.round or "—", "date": match.date or "—", "sets": None, "n": len(rows), "res": "—"})
    keep = stroke_metrics(stroke)
    return {"matches": ms, "strokes": strokes, "review": review, "_raw": raw,
            "metrics": [{"k": k, "g": g, "name": n, "sub": sub, "unit": u, "dec": dec, "noise": noise, "rel": rel,
                         "est": k in ESTIMATED}
                        for k, (g, n, sub, u, dec, noise, rel, _) in METRICS.items() if k in keep]}


def stroke_metrics(stroke: str) -> list[str]:
    """Report metrics of a stroke type (config/strokes/<stroke>.yaml), all when not configured."""
    import yaml
    from .config import CONFIG_DIR

    f = CONFIG_DIR / "strokes" / f"{stroke}.yaml"
    keys = yaml.safe_load(f.read_text(encoding="utf-8")).get("report_metrics") if f.exists() else None
    return [k for k in (keys or METRICS) if k in METRICS]


def thumbnail(video: Path, t: float, box: list | None, out: Path, width=360) -> bool:
    """Poster of a stroke for the video library: the frame of the impact, cropped around the player
    (16:10) when her box is known. Skipped when it already exists and is newer than the video."""
    if out.exists() and out.stat().st_mtime >= video.stat().st_mtime:
        return True
    if not shutil.which("ffmpeg"):
        return False
    vf = f"scale={width}:-2"
    if box:
        x0, y0, x1, y1 = box
        h = max(40.0, (y1 - y0) * 2.1)
        w = h * 1.6
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        vf = (f"crop='min({w:.0f},iw)':'min({h:.0f},ih)':"
              f"'max(0,min(iw-min({w:.0f},iw),{cx - w / 2:.0f}))':'max(0,min(ih-min({h:.0f},ih),{cy - h / 2:.0f}))',"
              f"scale={width}:-2")
    try:
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, t):.3f}", "-i", str(video), "-frames:v", "1",
                            "-vf", vf, "-q:v", "4", str(out)], capture_output=True, timeout=120)
    except subprocess.TimeoutExpired as e:
        fault("fotograma.colgado", f"{Path(video).name} a {t:.2f} s (informe)", exc=e)
        return False
    return r.returncode == 0 and out.exists()


def prepare(matches: list[Match], out_root: Path, stroke="forehand", player_id: str | None = None) -> dict:
    """Strokes and metrics with the measurement noise settled (shared by the report and the export).
    Each stroke keeps _dir, _window, _series and _phases (paths into the match folders)."""
    data = collect(matches, out_root, stroke, player_id)
    series_files = [(Path(r["_dir"]) / r["_series"], r["_phases"]) for r in data["strokes"]
                    if r["_series"] and (Path(r["_dir"]) / r["_series"]).exists()]
    auto = noise_from_series(series_files)
    for m in data["metrics"]:
        if m["k"] in auto:              # lower bound: never claim more precision than the provisional value
            m["noise"] = max(m["noise"], auto[m["k"]])
            m["noise_auto"] = auto[m["k"]]
    data["noise_auto"] = auto
    pairs = noise_from_pairs(data["strokes"])
    for m in data["metrics"]:
        if m["k"] in pairs:             # measured on her own equivalent strokes: replaces the provisional value
            # never below a third of the provisional value: a metric that barely varies would
            # otherwise make any tiny difference look real
            m["noise"] = max(pairs[m["k"]], auto.get(m["k"], 0.0), m["noise"] / 3)
            m["noise_pairs"] = pairs[m["k"]]
    data["noise_pairs"] = pairs
    data["noise_validated"] = bool(pairs)
    return data


def player_dict(matches: list[Match], player_id: str | None = None) -> dict:
    if not matches:
        return {}
    if player_id and player_id != matches[0].player.id:
        from .stages import opponent_profile
        return asdict(opponent_profile(matches[0]))
    return asdict(matches[0].player)


def practice_data(out_root: Path, dest: Path) -> dict | None:
    """Side view from practice videos (scripts/practice_videos.py), a separate source shown on its own
    screen: <output>/entrenamiento/entrenamiento.json (next to the match folders or one level up, for
    the test runs in <output>/_smoke). Clips are linked, not copied."""
    for d in (Path(out_root) / "entrenamiento", Path(out_root).parent / "entrenamiento"):
        f = d / "entrenamiento.json"
        if f.exists():
            try:
                pr = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                fault("entrada.ilegible", str(f), exc=e)
            pr["base"] = Path(os.path.relpath(d / "clips", dest)).as_posix()
            # the rule of the analysis applied to older files too: a contact not confirmed by the sound
            # is shown but never measured (in practice videos the wrist peak alone falls in the backswing)
            from . import practice
            for st in pr.get("strokes", []):
                if "audio" not in (st.get("source") or "") and not st.get("unconfirmed"):
                    st["unconfirmed"], st["metrics"] = True, {}
            pr["summary"], pr["views"] = practice.summarize(pr.get("strokes", [])), practice.views_count(pr.get("strokes", []))
            return pr
    return None


def stroke_views_of(d: Path) -> tuple[dict, dict]:
    """The replays / other cameras of a match folder's strokes (#218): {stroke key: [clip rows]} from
    view_clips.json and {stroke key: measures} from slowmo_measures.json (the stages view_clips and slowmo_fine);
    empty when they have not run."""
    from .view_stages import CLIPS_FILE, SLOWMO_FILE

    def load(name):
        f = _mf.at(d, name)
        try:
            doc = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        except (OSError, ValueError) as e:
            fault("entrada.ilegible", str(f), exc=e)
        return doc if isinstance(doc, dict) else {}

    clips: dict = {}
    cdoc = load(CLIPS_FILE)
    for c in cdoc.get("clips") or []:
        clips.setdefault(c.get("key"), []).append({**c, "_folder": cdoc.get("dir") or "view_clips"})
    slow = {m["key"]: m for m in (load(SLOWMO_FILE).get("strokes") or []) if m.get("key")}
    return clips, slow


def add_views(r: dict, clips: dict, slow: dict, d: Path, dest: Path) -> None:
    """r["views"]: the clips of the replays and other cameras that show this stroke, playable from the report
    (path relative to the report, where her impact is in each clip, speed); r["slowmo"]: what the slow-motion replay
    measured at the impact, beside the live value (never in its place). Only clips that exist."""
    from .views import CLIP_DIR, SLOWMO_MEASURES

    key = r.pop("_key", None)
    if key is None:
        return
    vs = []
    for c in clips.get(key, []):
        f = _mf.at(d, c["_folder"]) / c["file"]
        if not c.get("ok", True) or not f.exists():
            continue
        vs.append({"kind": c["kind"], "label": c.get("label"), "speed": c.get("speed"), "slowmo": c.get("slowmo"),
                   "clip": Path(os.path.relpath(f, dest)).as_posix(), "impact": c.get("impact_in_clip"),
                   "whole": bool(c.get("whole_shot")), "dur": c.get("clip_dur"), "method": c.get("method"),
                   "conf": c.get("confidence")})
    if vs:
        r["views"] = vs
    m = slow.get(key)
    if m and m.get("measures"):
        f = _mf.at(d, CLIP_DIR) / "slowmo" / m["clip"] if m.get("clip") else None
        r["slowmo"] = {"factor": m.get("slowmo"), "impact": m.get("impact_in_clip"), "by": m.get("impact_by"),
                       "clip": Path(os.path.relpath(f, dest)).as_posix() if f is not None and f.exists() else None,
                       "rows": [{"k": k, "n": n, "u": u, "v": m["measures"].get(k), "live": (m.get("live") or {}).get(k)}
                                for k, (n, u, _) in SLOWMO_MEASURES.items() if m["measures"].get(k) is not None]}


def build(matches: list[Match], out_root: Path, dest: Path | None = None, stroke="forehand",
          player: dict | None = None, player_id: str | None = None) -> Path:
    """Write the report (index.html + series/*.js) and return the path of index.html.

    matches: those of one player (the report is per player and stroke)."""
    if player is None:
        player = player_dict(matches, player_id)
    dest = Path(dest or out_root / "informe")
    (dest / "series").mkdir(parents=True, exist_ok=True)
    data = prepare(matches, out_root, stroke, player_id)
    shown_views: dict[str, tuple] = {}
    cam_h: dict = {}                                 # each stroke's court homography (its camera), for camera_gate
    for r in data["strokes"]:
        r.pop("_phases", None)
        d = Path(r["_dir"])
        if d.as_posix() not in shown_views:
            shown_views[d.as_posix()] = stroke_views_of(d)
        add_views(r, *shown_views[d.as_posix()], d, dest)
        r.pop("_dir")
        win, ser = r.pop("_window"), r.pop("_series")
        box = None
        if ser and (d / ser).exists():
            txt = (d / ser).read_text(encoding="utf-8")
            js = dest / "series" / f"{r['id']}.js"
            js.write_text(f"window.SERIES[{json.dumps(r['id'])}]={txt};", encoding="utf-8")
            r["series"] = f"series/{r['id']}.js"
            sj = json.loads(txt)
            cam_h[r["id"]] = sj.get("H")
            k = sj["impact"] - sj["first"]
            box = next((sj["box"][j] for j in (k, k - 1, k + 1, k - 2, k + 2) if 0 <= j < len(sj["box"]) and sj["box"][j]), None)
        if win and (_mf.at(d, "windows") / win).exists():
            r["video"] = Path(os.path.relpath(_mf.at(d, "windows") / win, dest)).as_posix()
            th = dest / "thumbs" / f"{r['id']}.jpg"
            th.parent.mkdir(exist_ok=True)
            if r.get("vImpact") is not None and thumbnail(_mf.at(d, "windows") / win, r["vImpact"], box, th):
                r["thumb"] = f"thumbs/{r['id']}.jpg"
        elif win:
            r["video"] = Path(os.path.relpath(_mf.at(d, "windows") / win, dest)).as_posix()
    raw = data.get("_raw", [])
    from .audit import stroke_values
    from .learn import CONDITIONS, content, learn_keys
    lk = [k for k in learn_keys() if not k.startswith("practice.")]
    for r, s in zip(data["strokes"], raw):          # what «Aprende su derecha» filters and summarises
        v = stroke_values(s)
        r["lv"] = {k: (round(v[k], 3) if isinstance(v[k], float) else v[k]) for k in lk
                   if v.get(k) is not None and not isinstance(v[k], (list, dict))}
        r["cl"] = {k: v.get(f"class.{k}") for k in CONDITIONS if v.get(f"class.{k}") is not None}
    data["learn"] = content()
    from .reliability import assess
    units = {c["key"]: c.get("unit") for ph in data["learn"]["phases"] for c in ph["checkpoints"] if not c["key"].startswith("practice.")}
    # the conditions built from technique (the kind of return) pass the same gate: a class that flips
    # with the phase instants (noise) is not offered as hers
    gated = ("class.return_type",)
    from .audit import JUDGED_TOO              # 06-12 (#171): shown outside «Aprende», judged the same way
    data["reliability"] = assess([s for s in raw if s.get("side") != "far"],
                                 {**JUDGED_TOO, **units, **{k: "" for k in gated}})
    for k in gated:
        if (data["reliability"].get(k) or {}).get("verdict") in ("ruido", "sesgo"):
            for r in data["strokes"]:
                (r.get("cl") or {}).pop(k.split(".", 1)[1], None)
    pairs_check(data["reliability"], data["strokes"])
    camera_gate(data["reliability"], [(r.get("match"), cam_h.get(r["id"]), s) for r, s in zip(data["strokes"], raw)
                                      if s.get("side") != "far"], set(units))
    data["metric_rel"] = REL_KEY
    from . import findings as F
    from .explain import model_view
    from .model import build_model
    dist = F.distributions(data)
    F.representativeness(data, dist)
    finds = F.discover(data)
    concl = F.conclusions(data, dist, finds)
    pair_of = {p["t"]: p["key"] for p in F._pairs(data["strokes"])}
    data["findings"] = [{"k": f.k, "t": f.title, "c": f.context, "A": [s["id"] for s in f.A], "B": [s["id"] for s in f.B],
                         "e": vars(f.effect), "v": list(f.verdict), "q": getattr(f, "q", None),
                         "pair": next((v for t, v in pair_of.items() if f.title.endswith(t)), "")} for f in finds]
    data["conclusions"] = [{"text": c.text, "conf": c.confidence, "level": c.level, "ids": [s["id"] for s in c.strokes[:40]],
                            "find": finds.index(c.finding) if c.finding in finds else None} for c in concl]
    data["rhythm"] = rhythm(data.get("_raw", []))
    data["model"] = model_view(build_model(data.pop("_raw", [])), stroke)
    data["player"] = player or {}
    data["stroke"] = stroke
    data["generated"] = time.strftime("%Y-%m-%d %H:%M")
    # 15-11 (#297, the Base in beta): what the reader must know about this version, said on its first screen
    from .config import load_config
    data["known_differences"] = list(((load_config().get("informe") or {}).get("diferencias_conocidas")) or [])
    data["practice"] = practice_data(out_root, dest)
    data["run_info"] = run_info(matches, out_root)
    # B4 (08-11): the serve report says how much of her serves it covers (her serves found against the points of her
    # serve the TV showed, tennisbio.point_count.serve_gaps), per match and in total, so it never seems to cover more
    own = matches[0].player.id if matches else None
    if stroke == "overhead" and (player_id is None or player_id == own):
        from .audit import serve_coverage_text
        data["run_info"]["serve_coverage"] = serve_coverage_text([(m.id, _layout.dir_of(out_root, m)) for m in matches])
    # the exports made with `tennisbio export` (PDF summary, video montages), linked from «Datos»
    data["exports"] = [Path(os.path.relpath(f, dest)).as_posix() for f in sorted(dest.parent.glob("exportar*/resumen.pdf"))
                       + sorted(dest.parent.glob("exportar*/montajes/*.mp4"))[:12]]
    ids = {r["id"] for r in data["strokes"]}
    for sub, ext in (("series", ".js"), ("thumbs", ".jpg")):          # strokes that no longer exist
        for f in (dest / sub).glob(f"*{ext}") if (dest / sub).exists() else []:
            if f.stem not in ids:
                f.unlink(missing_ok=True)
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False))
    out = dest / "index.html"
    out.write_text(html, encoding="utf-8")
    return out
