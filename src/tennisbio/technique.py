"""The technique model of one stroke: every body part and the racket at each of the 8 moments,
plus timing, footwork and the classes that describe the variant of the stroke.

Units: lengths in % of her body height (scale tracked per frame, so moving towards the camera or
a zoom does not change them), angles in degrees, positions on the court in metres, times in
seconds relative to the impact. Lateral values are signed towards her dominant side (+), so a
left-hander reads the same as a right-hander.

Each descriptor has a reliability from the TV camera (behind and above the near player): see
DESCRIPTORS. Depth (towards / away from the camera) is invisible in 2D, so anything that depends
on it is marked low or left out.
"""
import math

import warnings

import numpy as np

from .footwork import footwork
from .kinematics import joint_angle, line_turn, to_body_frame
from .skeleton import Skeleton

PHASES = ["ready", "takeback", "loaded", "acceleration", "impact", "extension", "finish", "recovery"]
# a stop of the hand at the top of the backswing this long or longer is a «false loop» (≥ 4 frames at 25 fps)
LOOP_PAUSE_S = 0.15
# the hand is «still» under this speed, body heights / s (≈ 0.7 m/s for a 1.84 m player): above the
# pose noise of a still wrist on TV (0.1-0.3, docs/validacion.md) and well under a backswing (1-5)
PAUSE_STILL_HPS = 0.4
# moving towards her own baseline faster than this at contact is «hitting while moving back» (a walking
# pace; the weight transfer of a stroke hit set moves the feet midpoint well under it)
BACK_AT_IMPACT_MPS = 0.8

# descriptor → (group, Spanish name, unit, reliability 1-3, description)
DESCRIPTORS = {
    # head and trunk
    "body_height": ("cuerpo", "Altura del cuerpo", "%", 3, "altura de la cabeza sobre el pie más bajo, % de su altura de pie"),
    "hip_height": ("piernas", "Altura de la cadera", "%", 3, "cadera sobre el pie más bajo, % de su altura"),
    "head_over_base": ("equilibrio", "Cabeza sobre la base", "%", 2, "cabeza respecto al centro de los pies (+ hacia su lado dominante), % de altura"),
    "head_vs_hips": ("equilibrio", "Cabeza respecto a la cadera", "%", 2, "lateral (+ lado dominante), % de altura"),
    "trunk_tilt": ("cuerpo", "Inclinación lateral del tronco", "°", 3, "eje cadera–hombros respecto a la vertical (+ hacia su lado dominante)"),
    "shoulder_tilt": ("cuerpo", "Inclinación de los hombros", "°", 3, "+ hombro dominante más bajo"),
    "hip_tilt": ("cuerpo", "Inclinación de la cadera", "°", 2, "+ cadera dominante más baja"),
    "shoulder_turn": ("cuerpo", "Giro de hombros", "°", 2, "0 = paralelos a la línea de fondo, 90 = de perfil, más de 90 = pasados de perfil; 2D (anchura con signo, corregida la oblicuidad de la cámara)"),
    "hip_turn": ("cuerpo", "Giro de cadera", "°", 2, "ídem"),
    "x_factor": ("cuerpo", "Separación hombros–cadera", "°", 2, "giro de hombros − giro de cadera"),
    "com_over_feet": ("equilibrio", "Peso entre los pies", "", 2, "centro de masas entre el pie dominante (0) y el otro (1)"),
    # legs
    "knee_dom": ("piernas", "Rodilla dominante", "°", 1, "ángulo 2D (180 = estirada); escorzo desde atrás"),
    "knee_non": ("piernas", "Rodilla no dominante", "°", 1, "ídem"),
    "base_width": ("piernas", "Anchura de la base", "%", 3, "distancia lateral entre tobillos, % de altura"),
    # arms
    "elbow_dom": ("brazo", "Codo dominante", "°", 2, "hombro–codo–muñeca (180 = estirado)"),
    "elbow_non": ("brazo", "Codo no dominante", "°", 2, "ídem"),
    "shoulder_abd_dom": ("brazo", "Separación del brazo dominante", "°", 2, "brazo respecto al tronco"),
    "shoulder_abd_non": ("brazo", "Separación del brazo libre", "°", 2, "ídem"),
    "wrist_dom_height": ("brazo", "Altura de la mano dominante", "%", 3, "sobre el pie más bajo, % de altura"),
    "wrist_dom_lateral": ("brazo", "Mano dominante, lateral", "%", 3, "respecto a la cadera (+ lado dominante)"),
    "wrist_dom_vs_shoulder": ("brazo", "Mano dominante respecto al hombro", "%", 3, "vertical (+ por encima)"),
    "wrist_dom_vs_hip": ("brazo", "Mano dominante respecto a la cadera", "%", 3, "vertical (+ por encima); en el impacto, altura del contacto respecto a la cadera"),
    "wrist_non_height": ("brazo", "Altura de la mano libre", "%", 3, "sobre el pie más bajo"),
    "wrist_non_lateral": ("brazo", "Mano libre, lateral", "%", 3, "respecto a la cadera (+ lado dominante)"),
    "hands_apart": ("brazo", "Separación entre manos", "%", 3, "pequeña = las dos manos en la raqueta"),
    "arm_extension": ("brazo", "Extensión del brazo dominante", "%", 2, "hombro–muñeca / longitud del brazo"),
    "elbow_dom_vs_shoulder": ("brazo", "Codo dominante respecto al hombro", "%", 3, "vertical (+ por encima), % de altura"),
    "elbow_dom_lateral": ("brazo", "Separación del codo dominante del cuerpo", "%", 3, "codo respecto al hombro dominante, lateral (+ hacia fuera), % de altura"),
    # racket (5 points, near side)
    "racket_head_vs_wrist": ("raqueta", "Cabeza de la raqueta respecto a la muñeca", "%", 1,
                             "vertical en la imagen (+ por encima); con la cámara inclinada, apuntar hacia la red también parece «arriba»"),
    "racket_angle": ("raqueta", "Inclinación de la raqueta", "°", 2, "eje empuñadura→punta respecto a la horizontal de la imagen"),
    "racket_forearm": ("raqueta", "Ángulo antebrazo–raqueta", "°", 2, "retraso de la muñeca (lag); 2D"),
    "racket_tip_height": ("raqueta", "Altura de la punta de la raqueta", "%", 2, "sobre el pie más bajo"),
    "racket_head_lateral": ("raqueta", "Cabeza de la raqueta respecto al hombro dominante", "%", 2,
                            "lateral, % de altura: + por fuera (al lado del cuerpo), − hacia la espalda"),
    "racket_tip_vs_head": ("raqueta", "Punta de la raqueta respecto a su cabeza", "%", 2, "vertical, % de altura: + la punta por encima de la cabeza"),
    "base_court_m": ("piernas", "Separación de los pies en la pista", "m", 2,
                     "distancia entre los apoyos sobre la pista (homografía): el punto medio talón–punta de cada pie "
                     "cuando la pose tiene los pies, si no los tobillos"),
    "front_foot_angle_deg": ("pies", "Orientación del pie de delante", "°", 2,
                             "talón → dedo gordo respecto a la línea de fondo: 0 = paralelo hacia el lado en que golpea, "
                             "90 = hacia la red, 180 = hacia el otro lado, − = la punta hacia atrás (solo con talones y puntas)"),
    "back_foot_angle_deg": ("pies", "Orientación del pie de atrás", "°", 2, "ídem, el pie de atrás"),
    "shoulder_width_ratio": ("tronco", "Hombros vistos desde detrás", "", 2, "anchura de los hombros / la máxima (1 = de frente a la red)"),
    "dom_shoulder_ahead": ("tronco", "Hombro dominante adelantado", "%", 1, "+ el hombro del brazo que golpea más hacia la red, % de altura"),
    "face_tilt": ("raqueta", "Cierre de la cara", "°", 2, "+ cuerdas hacia el suelo; en el impacto es una estimación"),
    "face_yaw": ("raqueta", "Dirección de la cara", "°", 2, "0 = hacia la red"),
}
# per-stroke (not per phase)
STROKE_DESCRIPTORS = {
    "head_motion_cm": ("equilibrio", "Movimiento de la cabeza en el impacto", "cm", 2, "±50 ms del impacto, relativo a la cadera"),
    "head_still_after_cm": ("equilibrio", "Cabeza quieta tras el impacto", "cm", 2,
                            "lo que más se mueve el centro de las orejas respecto al de los hombros en los 150 ms tras el impacto"),
    "t_takeback": ("ritmo", "Inicio de la preparación", "s", 2, "antes del impacto"),
    "t_loaded": ("ritmo", "Armado completo", "s", 2, "antes del impacto"),
    "t_acceleration": ("ritmo", "Inicio de la aceleración", "s", 2, "antes del impacto"),
    "t_finish": ("ritmo", "Terminación", "s", 2, "después del impacto"),
    "dur_preparation": ("ritmo", "Duración de la preparación", "s", 2, "inicio de preparación → armado"),
    "dur_forward": ("ritmo", "Duración del swing hacia delante", "s", 2, "armado → impacto"),
    "tempo_ratio": ("ritmo", "Relación preparación / swing", "", 2, "duración de la preparación / del swing"),
    "takeback_after_opp": ("ritmo", "Preparación tras el golpe rival", "s", 2, "inicio de su preparación desde el golpe del rival"),
    "takeback_vs_bounce": ("ritmo", "Preparación respecto al bote", "s", 2, "− = empieza antes del bote"),
    "takeback_vs_net": ("ritmo", "Preparación respecto a cuando la bola cruza la red", "s", 2,
                        "− = empieza a preparar antes de que la bola pase la red"),
    "loaded_vs_top": ("ritmo", "Armado respecto al punto más alto del bote", "s", 2, "− = termina de armar antes de que la bola llegue arriba"),
    "contact_vs_top": ("bola", "Contacto respecto al punto más alto del bote", "s", 2,
                       "− = golpea con la bola subiendo, + = cayendo (vuelo de la bola en 3D desde la cámara)"),
    "contact_height_m": ("bola", "Altura de la bola en el contacto", "m", 2, "su mano en el impacto, con su altura real"),
    "apex_height_m": ("bola", "Altura máxima del bote", "m", 1, "estimación (±0,3 m)"),
    "bounce_to_apex_s": ("bola", "Del bote al punto más alto", "s", 2, "vuelo de la bola en 3D"),
    "takeback_path": ("raqueta", "Recorrido de la mano en la preparación", "%", 2, "longitud del camino de la muñeca, % de altura"),
    "takeback_peak_vs_shoulder": ("raqueta", "Altura máxima de la mano en la preparación", "%", 2, "respecto al hombro (+ por encima)"),
    "swing_low_to_high": ("raqueta", "Trayectoria del swing (bajo → alto)", "°", 2, "dirección de la muñeca en los 100 ms previos al impacto"),
    "swing_rise_after": ("raqueta", "Subida tras el impacto", "%", 3, "subida de la muñeca en 150 ms tras el impacto"),
    "wrist_drop": ("raqueta", "Caída de la mano antes de acelerar", "%", 3, "del armado al punto más bajo"),
    "split_hop": ("pies", "Altura del split step", "%", 2, "salto, % de altura"),
    "loaded_vs_bounce": ("ritmo", "Armado completo respecto al bote", "s", 2, "− = ya armada cuando bota la bola"),
    "shoulders_open_first": ("ritmo", "Apertura de hombros antes que la cadera", "s", 2,
                             "máximo giro de la cadera − máximo giro de hombros (+ = los hombros empiezan a abrirse antes: apertura prematura)"),
    "acceleration_vs_bounce": ("ritmo", "Inicio de la aceleración respecto al bote", "s", 2, "+ = empieza a acelerar después del bote"),
    "takeback_vs_first_step": ("ritmo", "Giro respecto al primer paso", "s", 2, "− = empieza a girar antes de dar el primer paso (gira mientras se mueve)"),
    "hip_rise": ("piernas", "Empuje de piernas", "%", 2, "lo que sube la cadera del punto más bajo (armado/aceleración) al impacto, % de altura"),
    "weight_shift": ("equilibrio", "Transferencia de peso", "", 2, "cambio del peso entre los pies del armado al impacto (+ hacia el pie no dominante)"),
    "t_max_shoulder_turn": ("ritmo", "Máximo giro de hombros", "s", 2, "antes del impacto (élite ≈ 0,23 s, Landlinger 2010)"),
    "t_max_hip_turn": ("ritmo", "Máximo giro de cadera", "s", 2, "antes del impacto (élite ≈ 0,24 s, Landlinger 2010)"),
    "shoulder_brake": ("ritmo", "Frenado de los hombros antes del contacto", "%", 0,
                       "cuánto ha bajado la velocidad de giro de los hombros en el contacto respecto a su pico en el swing (100 = parados)"),
    "hip_drop_pct": ("piernas", "Cuánto baja la cadera", "%", 1, "de la espera a su punto más bajo antes del impacto, % de altura"),
    "hip_rise_after_pct": ("piernas", "Cuánto sube la cadera tras golpear", "%", 1, "de su punto más bajo al más alto tras el impacto (hasta +0,8 s), % de altura"),
    "hip_drop_cm": ("piernas", "Cuánto baja la cadera", "cm", 0, "de la espera a su punto más bajo antes del impacto, con su altura real"),
    "hip_rise_after_cm": ("piernas", "Cuánto sube la cadera tras golpear", "cm", 0, "del punto más bajo al más alto tras el impacto, con su altura real"),
    "feet_move_m": ("piernas", "Cuánto se mueven los pies al golpear", "m", 2, "lo que más se mueve un pie del armado al impacto (0 = pies plantados)"),
    "racket_lag_deg": ("raqueta", "Máximo retraso de la raqueta (lag)", "°", 0, "el menor ángulo antebrazo–raqueta del armado al impacto (menos = más retraso), donde la raqueta se ve"),
    "pause_at_loaded": ("ritmo", "Pausa en el armado", "s", 1,
                        "mano quieta (< 0,7 m/s) al final del armado; no dice si la raqueta se para"),
    "last_plant_vs_bounce": ("ritmo", "Último apoyo respecto al bote", "s", 2, "− = el último pie llega al suelo antes de que bote la bola"),
    "loaded_vs_last_plant": ("ritmo", "Armado completo respecto al último apoyo", "s", 2, "+ = termina de armar después de apoyar el último pie (corre girada y arma al final)"),
    "hand_on_handle": ("raqueta", "Mano en el mango", "%", 1, "distancia muñeca–final del mango, % de la longitud de la raqueta"),
    "racket_speed_rel": ("raqueta", "Velocidad de la raqueta (relativa)", "alt/s", 1, "punta antes y después del desenfoque, en alturas por segundo: solo para comparar sus golpes"),
}


def _deg(v):
    return None if v is None or not np.isfinite(v) else round(float(v), 1)


def _pct(v):
    return None if v is None or not np.isfinite(v) else round(float(v) * 100, 1)


def segment_ok(body: np.ndarray, sk: Skeleton, a: str, b: str, f: int, min_frac=0.65) -> bool:
    """False when the segment a→b points towards / away from the camera at frame f: its length in
    the image is then much shorter than its true length (its longest over the stroke), and any 2D
    angle using it is meaningless."""
    L = np.linalg.norm(body[:, sk[a]] - body[:, sk[b]], axis=-1)
    if not np.isfinite(L[f]) or not np.isfinite(L).any():
        return False
    return L[f] >= min_frac * np.nanpercentile(L, 95)


def posture(body: np.ndarray, img: np.ndarray, sk: Skeleton, f: int, scale: float) -> dict:
    """Body descriptors at frame f (body frame: hip centre, body heights, y up). Angles whose
    segments are foreshortened at that frame are left out."""
    q = body[f]
    seg = lambda a, b: segment_ok(body, sk, a, b, f)
    ds = sk.dom_sign
    j = lambda n: q[sk[n]]
    ok = lambda *ns: all(np.isfinite(q[sk[n]]).all() for n in ns)
    out = {}
    feet_y = np.nanmin([j("left_ankle")[1], j("right_ankle")[1]])
    if ok("nose") and np.isfinite(feet_y):
        out["body_height"] = _pct((j("nose")[1] - feet_y) * 1.08)          # nose → top of the head ≈ +8 %
    if np.isfinite(feet_y):
        out["hip_height"] = _pct(-feet_y)
    if ok("nose", "left_ankle", "right_ankle"):
        base_mid = (j("left_ankle")[0] + j("right_ankle")[0]) / 2
        out["head_over_base"] = _pct((j("nose")[0] - base_mid) * ds)
    if ok("nose"):
        out["head_vs_hips"] = _pct(j("nose")[0] * ds)
    sh_mid = (j("left_shoulder") + j("right_shoulder")) / 2
    if np.isfinite(sh_mid).all():
        out["trunk_tilt"] = _deg(math.degrees(math.atan2(sh_mid[0] * ds, sh_mid[1])))
    if ok("dom_shoulder", "non_shoulder") and seg("dom_shoulder", "non_shoulder"):     # not when side-on
        d = j("non_shoulder") - j("dom_shoulder")
        out["shoulder_tilt"] = _deg(math.degrees(math.atan2(d[1], abs(d[0]) + 1e-9)))     # + = dominant one lower
    if ok("dom_hip", "non_hip") and seg("dom_hip", "non_hip"):
        d = j("non_hip") - j("dom_hip")
        out["hip_tilt"] = _deg(math.degrees(math.atan2(d[1], abs(d[0]) + 1e-9)))
    # centre of mass from segment weights (Dempster, simplified), lateral, between the feet
    if ok("left_ankle", "right_ankle", "left_hip", "right_hip", "left_shoulder", "right_shoulder", "nose"):
        parts = [(j("nose"), .08), ((sh_mid + (j("left_hip") + j("right_hip")) / 2) / 2, .50)]
        for side in ("left", "right"):
            if ok(f"{side}_elbow"):
                parts.append((j(f"{side}_elbow"), .05))
            if ok(f"{side}_knee"):
                parts.append((j(f"{side}_knee"), .16))
        w = sum(p[1] for p in parts)
        cx = sum(p[0][0] * p[1] for p in parts) / w
        dfo, nfo = j("dom_ankle")[0], j("non_ankle")[0]
        if abs(nfo - dfo) > 0.04:
            out["com_over_feet"] = round(float(np.clip((cx - dfo) / (nfo - dfo), -0.5, 1.5)), 2)
    for side, key in (("dom", "knee_dom"), ("non", "knee_non")):
        if ok(f"{side}_hip", f"{side}_knee", f"{side}_ankle") and seg(f"{side}_hip", f"{side}_knee") and seg(f"{side}_knee", f"{side}_ankle"):
            out[key] = _deg(joint_angle(j(f"{side}_hip")[None], j(f"{side}_knee")[None], j(f"{side}_ankle")[None])[0])
    if ok("left_ankle", "right_ankle"):
        out["base_width"] = _pct(abs(j("left_ankle")[0] - j("right_ankle")[0]))
    trunk_axis = sh_mid                                                     # hips are the origin
    for side, ek, ak in (("dom", "elbow_dom", "shoulder_abd_dom"), ("non", "elbow_non", "shoulder_abd_non")):
        if ok(f"{side}_shoulder", f"{side}_elbow", f"{side}_wrist") and seg(f"{side}_shoulder", f"{side}_elbow") \
                and seg(f"{side}_elbow", f"{side}_wrist"):
            out[ek] = _deg(joint_angle(j(f"{side}_shoulder")[None], j(f"{side}_elbow")[None], j(f"{side}_wrist")[None])[0])
        if ok(f"{side}_shoulder", f"{side}_elbow") and np.isfinite(trunk_axis).all() and seg(f"{side}_shoulder", f"{side}_elbow"):
            down = -trunk_axis                                               # from the shoulders towards the hips
            arm = j(f"{side}_elbow") - j(f"{side}_shoulder")
            c = float(down @ arm / (np.linalg.norm(down) * np.linalg.norm(arm) + 1e-9))
            out[ak] = _deg(math.degrees(math.acos(np.clip(c, -1, 1))))
    if ok("dom_wrist") and np.isfinite(feet_y):
        out["wrist_dom_height"] = _pct(j("dom_wrist")[1] - feet_y)
        out["wrist_dom_vs_hip"] = _pct(j("dom_wrist")[1])                 # the hips are the origin
        out["wrist_dom_lateral"] = _pct(j("dom_wrist")[0] * ds)
        if ok("dom_shoulder"):
            out["wrist_dom_vs_shoulder"] = _pct(j("dom_wrist")[1] - j("dom_shoulder")[1])
    # the elbow: high or low against the shoulder, and away from or tucked to the body (coaches use
    # both to tell the "beside the body" backswing from the "around the back" one)
    if ok("dom_elbow", "dom_shoulder"):
        out["elbow_dom_vs_shoulder"] = _pct(j("dom_elbow")[1] - j("dom_shoulder")[1])
        out["elbow_dom_lateral"] = _pct((j("dom_elbow")[0] - j("dom_shoulder")[0]) * ds)
    if ok("non_wrist") and np.isfinite(feet_y):
        out["wrist_non_height"] = _pct(j("non_wrist")[1] - feet_y)
        out["wrist_non_lateral"] = _pct(j("non_wrist")[0] * ds)
    if ok("dom_wrist", "non_wrist"):
        out["hands_apart"] = _pct(np.linalg.norm(j("dom_wrist") - j("non_wrist")))
    if ok("dom_shoulder", "dom_elbow", "dom_wrist"):
        L = np.linalg.norm(j("dom_elbow") - j("dom_shoulder")) + np.linalg.norm(j("dom_wrist") - j("dom_elbow"))
        out["arm_extension"] = _pct(np.linalg.norm(j("dom_wrist") - j("dom_shoulder")) / (L + 1e-9))
    return {k: v for k, v in out.items() if v is not None}


CURVE_T = np.round(np.arange(-1.2, 0.8001, 0.04), 2)       # s from contact: the curves of the report


def stroke_curves(img: np.ndarray, sk: Skeleton, scale: np.ndarray, impact: int, fps: float, kps: dict | None) -> dict:
    """Heights through the stroke, in % of her height above the ground (her lowest foot), sampled
    every 40 ms from 1.2 s before contact to 0.8 s after: head, hips, hitting hand and racket head.
    The report draws them under the video and as her typical curve (median and usual band)."""
    from .kinematics import smooth

    T = len(img)
    def mean_y(*names):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)        # joints not seen in a frame
            return np.nanmean(img[:, [sk[n] for n in names], 1], axis=1)

    # the ground under her body: midway between her ankles (seen from behind, the lowest ankle is the
    # one further back and puts the ground too low when the feet are apart along the court), smoothed
    # over a short window; ankles are ~8 cm above the ground (Winter: 0.039 of the height)
    raw = mean_y("left_ankle", "right_ankle")
    # a misdetected ankle makes the ground jump for a few frames: compared with the median of the
    # surrounding 0.3 s, a jump of more than 8 % of her height is dropped before smoothing
    k = max(1, int(round(0.15 * fps)))
    pad = np.r_[np.full(k, np.nan), raw, np.full(k, np.nan)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        med = np.nanmedian(np.lib.stride_tricks.sliding_window_view(pad, 2 * k + 1), axis=1)
    with np.errstate(invalid="ignore"):
        raw = np.where(np.abs(raw - med) > 0.08 * scale, np.nan, raw)
    ground = smooth(raw, fps, 0.06) + 0.039 * scale
    ok_g = np.isfinite(ground)
    # the head from behind: the nose is often hidden; ears and eyes are at about the same height
    head = img[:, sk["nose"], 1].copy()
    for alt in (mean_y("left_ear", "right_ear"), mean_y("left_eye", "right_eye")):
        head = np.where(np.isfinite(head), head, alt)
    series = {"head": head, "hip": mean_y("left_hip", "right_hip"), "hand": img[:, sk["dom_wrist"], 1]}
    rk = np.full(T, np.nan)
    for key, k in (kps or {}).items():
        f = int(key)
        if 0 <= f < T and k is not None:
            k = np.asarray(k, float)
            rk[f] = (k[0, 1] + k[1, 1]) / 2
    series["racket"] = rk
    t_f = (np.arange(T) - impact) / fps
    # (the camera from the court lines would remove the perspective of the feet, but its focal length
    # is uncertain and it put her head 15 % too low on the US Open clip; her own body in the image is
    # the more reliable ruler)
    # frames where her body does not fit (a misdetected ankle moves the ground, and every curve with
    # it): hips at 33-68 % of her height, head at 65-115 %; those frames are dropped, not drawn
    with np.errstate(invalid="ignore"):
        hip_h, head_h = (ground - series["hip"]) / scale * 100, (ground - series["head"]) / scale * 100
        ok_g &= np.isfinite(hip_h) & (hip_h >= 33) & (hip_h <= 68) & ~((head_h < 65) | (head_h > 115))
    lims = {"hand": (15, 135), "racket": (15, 150)}
    out = {}
    for name, y in series.items():
        h = np.where(ok_g & np.isfinite(y), (ground - y) / scale * 100, np.nan)
        if name in lims:
            with np.errstate(invalid="ignore"):
                h[(h < lims[name][0]) | (h > lims[name][1])] = np.nan
        if name != "racket":                        # the racket is seen in few frames: not smoothed
            with np.errstate(invalid="ignore"):
                h = smooth(h, fps, 0.06)
        ok = np.isfinite(h)
        if ok.sum() < 3:
            continue
        v = np.interp(CURVE_T, t_f[ok], h[ok], left=np.nan, right=np.nan)
        # no value where the samples around are missing for more than 0.1 s (no invented curve)
        near = np.array([np.min(np.abs(t_f[ok] - t)) for t in CURVE_T])
        v[near > 0.1] = np.nan
        out[name] = [None if not np.isfinite(x) else round(float(x), 1) for x in v]
    return out


HEAD_AFTER_S = 0.15


def head_after_impact(body: np.ndarray, sk: Skeleton, impact: int, fps: float, window_s: float = HEAD_AFTER_S) -> float | None:
    """How still the head stays after contact (Lafont 2008: experts keep it on the contact point after
    hitting): the largest move, in body heights, of the middle of the ears relative to the middle of the
    shoulders from the contact to `window_s` after it. The ears, not the nose: from behind the nose is
    hidden and the model guesses it. Relative to the shoulders, so that running, the camera and the trunk
    turning of the finish cancel out; what is left is the head moving on the trunk (lifting or turning
    to look at the ball). body: to_body_frame. None when the contact or too many frames lack both ears."""
    k = max(1, int(round(window_s * fps)))
    if impact < 0 or impact + k >= len(body):
        return None
    ears = (body[:, sk["left_ear"]] + body[:, sk["right_ear"]]) / 2
    shoulders = (body[:, sk["left_shoulder"]] + body[:, sk["right_shoulder"]]) / 2
    seg = (ears - shoulders)[impact:impact + k + 1]
    ok = np.isfinite(seg).all(axis=1)
    if not ok[0] or ok.sum() < max(2, (2 * len(seg) + 2) // 3):
        return None
    return float(np.max(np.linalg.norm(seg[ok] - seg[0], axis=1)))


def body_moves(out: dict, img: np.ndarray, sk: Skeleton, scale: np.ndarray, impact: int, fps: float, ev: dict,
               H: np.ndarray | None, height_m: float | None, feet: np.ndarray | None = None) -> None:
    """What the user asked to see on the frames, as measures of every stroke:

    - lowering and rising: hip height above the ground (stroke_curves) at the ready position, its
      lowest point before contact and its highest point after contact (to +0.8 s); how much it drops
      and how much it rises, in % of her height and in cm with her real height;
    - the base: distance between her feet on the court (homography, metres) when loaded, at contact
      and at the finish, and how far each foot moves from loaded to contact (planted or moving); the
      feet are the ground contacts (heel–toe middles) when `feet` (footpoints.clean_feet) is given;
    - where the trunk faces at the finish: from behind, the shoulder line looks shorter the more it
      has turned; the hitting shoulder higher in the image is further forward (towards the net)."""
    s, ph = out["stroke"], out["phases"]
    hc = out["curves"].get("hip")
    if hc:
        hv = np.array([np.nan if x is None else x for x in hc], float)
        # the hip joint stands at ~50 % of the height, ~42 % in a deep load, a few % more in a jump:
        # outside 38-58 % it is a misdetected ankle or hip, not her
        with np.errstate(invalid="ignore"):
            hv[(hv < 38) | (hv > 58)] = np.nan
        t0 = (ev["ready"] - impact) / fps if ev.get("ready") is not None else None
        t_tb = (ev["takeback"] - impact) / fps if ev.get("takeback") is not None else None
        # up to a little after the finish: later she is running back, not rising from the stroke
        t_end = min(0.8, (ev["finish"] - impact) / fps + 0.15) if ev.get("finish") is not None else 0.5
        if t0 is not None and np.isfinite(hv).any():
            ok = np.isfinite(hv)
            i0 = int(np.argmin(np.where(ok, np.abs(CURVE_T - t0), np.inf)))
            if t0 < CURVE_T[0] and (t_tb is None or CURVE_T[i0] < t_tb):   # ready before the curve: its first
                t0 = CURVE_T[i0]                                            # sample, still before the preparation
            pre = ok & (CURVE_T >= CURVE_T[i0]) & (CURVE_T <= 0.04)
            post = ok & (CURVE_T >= 0) & (CURVE_T <= t_end)
            if abs(CURVE_T[i0] - t0) <= 0.1 and pre.sum() >= 3 and post.sum() >= 2:
                lo = int(np.flatnonzero(pre)[np.argmin(hv[pre])])
                hi = int(np.flatnonzero(post)[np.argmax(hv[post])])
                s["hip_drop_pct"] = round(float(hv[i0] - hv[lo]), 1)
                s["hip_rise_after_pct"] = round(float(hv[hi] - hv[lo]), 1)
                s["t_hip_lowest"], s["t_hip_highest"] = float(CURVE_T[lo]), float(CURVE_T[hi])
                if height_m:
                    s["hip_drop_cm"] = round(s["hip_drop_pct"] * height_m, 0)
                    s["hip_rise_after_cm"] = round(s["hip_rise_after_pct"] * height_m, 0)
    if H is not None:
        from .court_metrics import feet_on_court
        feet_c = {}
        for p in ("loaded", "impact", "finish"):
            ff = feet_on_court(img, ev.get(p), sk, H, feet)
            if ff is not None:
                d = float(np.linalg.norm(ff[0] - ff[1]))
                if 0.1 <= d <= 2.5:                    # beyond that a misdetected ankle
                    feet_c[p] = ff
                    ph.setdefault(p, {})["base_court_m"] = round(d, 2)
        if "loaded" in feet_c and "impact" in feet_c:
            mv = max(float(np.linalg.norm(feet_c["impact"][i] - feet_c["loaded"][i])) for i in (0, 1))
            if mv <= 3:
                s["feet_move_m"] = round(mv, 2)
    f0 = ev.get("finish")
    if f0 is not None:
        w = np.abs(img[:, sk["left_shoulder"], 0] - img[:, sk["right_shoulder"], 0]) / scale
        # the hand is highest (the finish instant) before the trunk has finished turning: the trunk is read
        # at its most turned frame in the 0.3 s after it (hitting shoulder forward, line shortest)
        w0 = np.nanpercentile(w, 95) if np.isfinite(w).sum() >= 5 else np.nan
        dyv = (img[:, sk["dom_shoulder"], 1] - img[:, sk["non_shoulder"], 1]) / scale * 100
        cand = [g for g in range(f0, min(len(img), f0 + int(round(0.3 * fps)) + 1)) if np.isfinite(w[g]) and np.isfinite(dyv[g])]
        f = min(cand, key=lambda g: (w[g] / w0) if dyv[g] < 0 else 2 + w[g] / w0) if cand and np.isfinite(w0) else None
        if f is not None:
            out["stroke"]["t_trunk_finish"] = round((f - impact) / fps, 3)
            ratio = float(w[f] / w0)
            dy = float(dyv[f])
            ph.setdefault("finish", {})["shoulder_width_ratio"] = round(ratio, 2)
            ph["finish"]["dom_shoulder_ahead"] = round(-dy, 1)          # + = hitting shoulder towards the net
            c = out["classes"]
            if ratio >= 0.8:
                c["finish_trunk"] = "de frente a la red"
            elif dy < -2:
                c["finish_trunk"] = ("girado hasta mirar a la valla del lado de su revés" if ratio < 0.45
                                     else "girado tres cuartos hacia el lado de su revés")
            elif dy > 2:
                # the hitting hand tells which is right: if it crossed to the other side of the body the
                # trunk did turn and the two shoulders are swapped (common when they overlap): no value
                hip_x = (img[f, sk["left_hip"], 0] + img[f, sk["right_hip"], 0]) / 2
                across = (img[f, sk["dom_wrist"], 0] - hip_x) * sk.dom_sign / scale[f] * 100
                if not (np.isfinite(across) and across < -5):
                    c["finish_trunk"] = "poco girado: el pecho sigue hacia la valla de su derecha (terminación corta o en látigo)"


def racket_at(kps: dict, img: np.ndarray, sk: Skeleton, f: int, scale: float, feet_img_y: float, faces: dict | None,
              first_face: int | None, estimate: bool = False) -> dict:
    """Racket descriptors at clip frame f from its 5 keypoints (0 tip, 1 throat, 2 butt, 3/4 sides)."""
    out = {}
    k = kps.get(str(f)) if kps else None
    if k is None and kps:          # the racket found 1-2 frames away (≤ 40 ms at 50 fps): the same position
        k = next((kps[str(g)] for g in (f - 1, f + 1, f - 2, f + 2) if str(g) in kps and kps[str(g)] is not None), None)
    w = img[f, sk["dom_wrist"]]
    if k is not None and np.isfinite(w).all():
        k = np.asarray(k, float)
        tip, butt = k[0], k[2]
        head = (k[0] + k[1]) / 2
        out["racket_head_vs_wrist"] = _pct((w[1] - head[1]) / scale)
        d = tip - butt
        out["racket_angle"] = _deg(math.degrees(math.atan2(-d[1], abs(d[0]) + 1e-9)))
        e = img[f, sk["dom_elbow"]]
        if np.isfinite(e).all():
            fa = w - e
            c = float(fa @ d / (np.linalg.norm(fa) * np.linalg.norm(d) + 1e-9))
            out["racket_forearm"] = _deg(math.degrees(math.acos(np.clip(c, -1, 1))))
        if np.isfinite(feet_img_y):
            out["racket_tip_height"] = _pct((feet_img_y - tip[1]) / scale)
        nose = img[f, sk["nose"]]
        if np.isfinite(nose).all():          # + the tip above her head (image vertical)
            out["racket_tip_vs_head"] = _pct((nose[1] - tip[1]) / scale)
        sh = img[f, sk["dom_shoulder"]]
        if np.isfinite(sh).all():         # + outside the hitting shoulder (beside the body), − towards her back
            out["racket_head_lateral"] = _pct((head[0] - sh[0]) * sk.dom_sign / scale)
    if faces and first_face is not None:
        i = f - first_face
        if 0 <= i < len(faces.get("tilt", [])):
            # the face is seen on a few frames and filled in between: away from the impact (an estimate by
            # definition, flagged as such) it counts only with a frame where it was seen within ±2 frames,
            # not filled in across a long gap
            obs = faces.get("observed") or []
            seen = any(obs[j] for j in range(max(0, i - 2), min(len(obs), i + 3))) if obs else True
            if faces["tilt"][i] is not None and (seen or estimate):
                out["face_tilt"] = _deg(faces["tilt"][i])
            if faces["yaw"][i] is not None and (seen or estimate):
                out["face_yaw"] = _deg(faces["yaw"][i])
            tips = faces.get("tip") or []
            if i < len(tips) and tips[i] and seen:          # #100: where the tip points (seen, never filled in)
                out["tip_points_to"] = tips[i]
            if faces["label"][i]:
                out["face_points_to"] = faces["label"][i]
                out["face_observed"] = bool(faces["observed"][i])
    return {k: v for k, v in out.items() if v is not None}


def stance_class(dom: np.ndarray, non: np.ndarray, stroke: str, dom_sign: int) -> tuple[str, float]:
    """4 stances from the feet on the court (see court_metrics.stance: one definition everywhere)."""
    from .court_metrics import stance

    kind, a = stance(dom, non, stroke, dom_sign)
    return kind, round(a, 1)


def finish_class(body: np.ndarray, sk: Skeleton, f: int, racket: dict, stroke: str = "forehand") -> str | None:
    """Where the swing ends: over the shoulder, around the body, windshield-wiper or reverse."""
    q = body[f]
    w, ns, ds_ = q[sk["dom_wrist"]], q[sk["non_shoulder"]], q[sk["dom_shoulder"]]
    if not (np.isfinite(w).all() and np.isfinite(ns).all() and np.isfinite(ds_).all()):
        return None
    lat = w[0] * sk.dom_sign                        # + = still on her dominant side
    above_sh = w[1] - max(ns[1], ds_[1])
    if stroke == "backhand":                        # a backhand ends on her dominant side: mirrored,
        lat = -lat                                  # and it has no "reverse" finish
        if lat > -0.03:
            return "corta (delante)"
        return "sobre el hombro" if above_sh > -0.03 else "baja"
    if lat > 0.05 and above_sh > 0.08:
        return "látigo (sobre el mismo hombro)"     # buggy whip / reverse: ends above the head, on the hitting side
    if lat > -0.03:
        return "limpiaparabrisas"                   # wrist stays in front, the racket turns over
    if above_sh > -0.03:
        return "sobre el hombro"
    return "alrededor del cuerpo (cintura contraria)"


SERVICE_FROM_NET_M = 6.40                # the service line, from the net
# from her baseline (court y grows into the court): 11.885 − 6.40 = 5.485 m. Until 20-10 it was 6.40 m (the
# distance from the net taken as from the baseline): «volea» began 0.9 m inside the service line.
SERVICE_LINE_M = 11.885 - SERVICE_FROM_NET_M


# half volley: hit less than HALF_VOLLEY_S after the bounce with the hand below HALF_VOLLEY_PCT % of her
# height (one rule for the class and for the review flag of clip_pipeline)
HALF_VOLLEY_S = 0.15
HALF_VOLLEY_PCT = 45.0
# no bounce seen behind the service line (situations.py): the ball followed before the impact (seen in at
# least BALL_SEEN_MIN of the frames where the bounce is looked for, never lost more than BALL_GAP_MAX_S),
# her feet from MIDCOURT_BACK_M (behind her baseline) to the service line
BALL_SEEN_MIN = 0.7
BALL_GAP_MAX_S = 0.12
MIDCOURT_BACK_M = -0.5
MIDCOURT_VOLLEYS = ("volea fuera de la línea de saque", "volea de fondo a media pista")


def half_volley(bounce_to_impact_s, contact_h) -> bool | None:
    """Hit just after the bounce and low (None without a bounce: nothing to say)."""
    if bounce_to_impact_s is None:
        return None
    return bounce_to_impact_s < HALF_VOLLEY_S and (contact_h if contact_h is not None else 100) < HALF_VOLLEY_PCT


def ball_followed(gap_s, seen_share) -> bool | None:
    """The ball was followed before the impact well enough that a missing bounce means no bounce."""
    if gap_s is None or seen_share is None:
        return None
    return seen_share >= BALL_SEEN_MIN - 1e-9 and gap_s <= BALL_GAP_MAX_S + 1e-9


def contact_type(bounce_to_impact_s, contact_h, ball_hit: bool | None, court_pos, ball_gap_s=None,
                 ball_seen=None, full_swing: bool | None = None) -> str | None:
    """After the bounce, half volley (hit just after the bounce, low) or volley (no bounce on her side
    while the ball was followed, inside the service line). Behind the service line with no bounce
    (situations.py): «volea de fondo a media pista» with a groundstroke swing (full_swing), else «volea
    fuera de la línea de saque», only when the ball was followed (ball_gap_s, ball_seen) and the hand was
    not low (a low one may be a half volley whose bounce was too close to see). None when the ball tells
    nothing."""
    if bounce_to_impact_s is not None:
        if half_volley(bounce_to_impact_s, contact_h):
            return "media volea"
        return "tras el bote"
    if ball_hit and court_pos is not None and court_pos[1] > SERVICE_LINE_M:
        return "volea"
    if (ball_hit and court_pos is not None and MIDCOURT_BACK_M - 1e-9 <= court_pos[1] <= SERVICE_LINE_M
            and ball_followed(ball_gap_s, ball_seen) and contact_h is not None and contact_h >= HALF_VOLLEY_PCT):
        return MIDCOURT_VOLLEYS[1] if full_swing else MIDCOURT_VOLLEYS[0]
    return None


def height_class(contact_h) -> str | None:
    """Height of the contact (class ball_height) from the hand height, % of her height."""
    if contact_h is None:
        return None
    return ("rodilla" if contact_h < 35 else "cadera" if contact_h < 50 else "cintura-pecho" if contact_h < 65
            else "pecho-hombro" if contact_h < 80 else "por encima del hombro")


def situation(m: dict, court_pos, displacement, t_avail, contact_h, dom_sign: int) -> dict:
    """Detailed situation of the ball she receives and of her position (classes used by the model)."""
    out = {}
    if t_avail is not None:
        out["ball_speed"] = "muy rápida" if t_avail < 0.9 else "rápida" if t_avail < 1.15 else "media" if t_avail < 1.5 else "lenta"
    if contact_h is not None:
        out["ball_height"] = height_class(contact_h)
    if court_pos is not None:
        x, y = court_pos
        out["depth"] = ("dentro de la pista" if y > 0.5 else "sobre la línea" if y > -0.5 else "1-2 m detrás" if y > -2
                        else "2-4 m detrás" if y > -4 else "muy atrás")
        lat = x * dom_sign
        out["court_side"] = "lado de su derecha" if lat > 0.5 else "lado de su revés" if lat < -0.5 else "centro"
    if displacement is not None:
        out["width"] = "centrada" if displacement < 1.2 else "abierta" if displacement < 2.6 else "muy abierta"
    defence = ((t_avail is not None and t_avail < 0.9) or (displacement or 0) > 3.0
               or (court_pos is not None and court_pos[1] < -3.5 and (t_avail or 9) < 1.2))
    attack = ((court_pos is not None and court_pos[1] > 0.5) or
              (contact_h is not None and contact_h > 60 and (t_avail or 0) > 1.3 and (displacement or 0) < 1.5))
    out["intent"] = "defensa" if defence else "ataque" if attack else "neutra"
    return out


def loaded_pause(dw: np.ndarray, fps: float, loaded: int, takeback: int | None, impact: int) -> float | None:
    """Seconds the dominant hand stays still at the end of the backswing (0 = no pause). dw: (T, 2)
    dominant wrist in the body frame (body heights). None when not measurable.

    Still = wrist speed under PAUSE_STILL_HPS (an absolute speed, smoothed over 0.1 s so the pose
    noise is the same at 25 and 50 fps). The stretch must reach within 0.1 s of the end of the
    backswing and lies in [max(takeback, loaded − 0.4 s), impact − 0.1 s]: the ready position and
    the forward swing are never counted. Validated in docs/validacion.md («Pausa arriba»): the former
    threshold, 30 % of the swing peak, took the slow end of the backswing for a pause."""
    from .kinematics import smooth, speed
    s = lambda t: int(round(t * fps))
    wv = smooth(speed(dw, fps), fps, 0.1)
    lo = max(0, loaded - s(0.4)) if takeback is None else max(takeback, loaded - s(0.4))
    hi = impact - max(2, s(0.1))
    if hi < lo or np.isfinite(wv[lo:hi + 1]).mean() < 0.6:
        return None
    near, best, i = max(1, s(0.1)), 0, lo
    while i <= hi:
        if np.isfinite(wv[i]) and wv[i] < PAUSE_STILL_HPS:
            j = i
            while j + 1 <= hi and np.isfinite(wv[j + 1]) and wv[j + 1] < PAUSE_STILL_HPS:
                j += 1
            if i - near <= loaded <= j + near:
                if i == lo and takeback is None:     # unbounded: it may be the ready position
                    return None
                best = max(best, j - i)
            i = j + 1
        else:
            i += 1
    return round(best / fps, 3)


def stroke_technique(img: np.ndarray, conf: np.ndarray, sk: Skeleton, fps: float, scale: np.ndarray, impact: int,
                     phases: dict, stroke: str, H: np.ndarray | None = None, opp: int | None = None,
                     bounce: int | None = None, faces: dict | None = None, split_hop: float | None = None,
                     context: dict | None = None, feet=None, feet_conf=None) -> dict:
    """Everything that describes one stroke. phases: {name: clip frame or None}. feet / feet_conf:
    run.feet (T, 6, 2) and run.feet_conf (T, 6) when the pose has heels and toes (hybrid pose); with
    them stance, base, steps and the feet on the court come from the ground contacts and the foot
    direction and the pivot of the back foot are measured; without them everything is as before."""
    from .footpoints import clean_feet, foot_reading

    fk = clean_feet(feet, feet_conf)
    body = to_body_frame(img, sk, scale)
    T = len(img)
    ev = {p: (phases.get(p) if phases.get(p) is not None and 0 <= phases.get(p) < T else None) for p in PHASES}
    kps = (faces or {}).get("keypoints") or {}
    first_face = (faces or {}).get("first")
    out = {"phases": {}, "stroke": {}, "classes": {}, "footwork": {}}
    # turns from the baseline (the court gives the camera's oblique view of her); 0-180°, see line_turn
    sh = line_turn(img, sk, "shoulder", scale=scale, H=H, coil=-1 if stroke == "backhand" else 1)
    hp = line_turn(img, sk, "hip", scale=scale, H=H, coil=-1 if stroke == "backhand" else 1)
    height_m = (context or {}).get("height_m")
    feet_check = {}

    def at(p, f, main=False):
        d = posture(body, img, sk, f, float(scale[f]))
        if np.isfinite(sh[f]):
            d["shoulder_turn"] = _deg(sh[f])
        if np.isfinite(hp[f]):
            d["hip_turn"] = _deg(hp[f])
        if "shoulder_turn" in d and "hip_turn" in d and p in ("takeback", "loaded", "acceleration"):
            d["x_factor"] = round(d["shoulder_turn"] - d["hip_turn"], 1)     # meaningful only while coiled
        with np.errstate(all="ignore"):
            fy = np.nanmax(img[f, [sk["left_ankle"], sk["right_ankle"]], 1]) if np.isfinite(img[f, [sk["left_ankle"], sk["right_ankle"]], 1]).any() else np.nan
        d.update(racket_at(kps, img, sk, f, float(scale[f]), fy, faces, first_face, estimate=p == "impact"))
        if fk is not None and H is not None and p in ("loaded", "impact"):     # foot direction on the court
            for which in ("front", "back"):
                a, why = foot_reading(fk, f, sk, H, which, stroke, scale, height_m, fps)
                if a is not None:
                    d[f"{which}_foot_angle_deg"] = round(a, 1)
                if main:            # why a foot direction is missing (reliability: share of hidden toes)
                    feet_check[f"{p}.{which}"] = why
        return d

    for p, f in ev.items():
        if f is None:
            continue
        d = at(p, f, main=True)
        out["phases"][p] = d
        # repeatability: the same measure 1-2 frames (20-80 ms) either side of the phase instant. The
        # instant itself is only known to ±1-2 frames, so a measure that jumps more than that between
        # neighbouring frames than it differs between her strokes is noise, not technique (see reliability)
        near = [at(p, g) for g in (f - 2, f - 1, f + 1, f + 2) if 0 <= g < T]
        for k, v in d.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                vs = [n[k] for n in near if isinstance(n.get(k), (int, float)) and not isinstance(n.get(k), bool)]
                if len(vs) >= 2:
                    out.setdefault("jitter", {})[f"{p}.{k}"] = round(float(np.median(np.abs(np.asarray(vs) - v))), 2)
        # the pose itself, hip-centred, in body heights, dominant side to the right (+x): averaged
        # over strokes it gives the "mean skeleton" of each moment
        q = body[f] * np.array([sk.dom_sign, 1.0])
        if sk.dom_sign < 0:                       # left-hander: swap left/right joints so "right" = dominant
            q = q[[0, 2, 1, 4, 3, 6, 5, 8, 7, 10, 9, 12, 11, 14, 13, 16, 15]]
        out.setdefault("pose", {})[p] = [None if not np.isfinite(v).all() else [round(float(v[0]), 3), round(float(v[1]), 3)]
                                         for v in q]
    # her body and racket at each moment of the ball (ball3d.flights): when it crosses the net, when it
    # bounces, at the top of its bounce; and in which phase of her stroke she is then
    bm = (context or {}).get("ball") or {}
    order = [(p, ev[p]) for p in PHASES if ev[p] is not None]
    for name, f in (("ball_net", bm.get("net_frame")), ("ball_bounce", bounce), ("ball_top", bm.get("apex_frame"))):
        if f is None or not 0 <= f < T or f > impact:
            continue
        d = posture(body, img, sk, f, float(scale[f]))
        if np.isfinite(sh[f]):
            d["shoulder_turn"] = _deg(sh[f])
        fy = np.nanmax(img[f, [sk["left_ankle"], sk["right_ankle"]], 1])
        d.update(racket_at(kps, img, sk, f, float(scale[f]), fy, faces, first_face))
        before = [p for p, fp in order if fp <= f]
        d["t_to_contact"] = round((impact - f) / fps, 3)
        out["phases"][name] = d
        out.setdefault("ball_phase_of_stroke", {})[name] = before[-1] if before else "ready"
    out["curves"] = stroke_curves(img, sk, scale, impact, fps, kps)
    # timing
    s = out["stroke"]
    body_moves(out, img, sk, scale, impact, fps, ev, H, (context or {}).get("height_m"), fk)
    # lag: the smallest forearm–racket angle from the end of the backswing to just before contact, over
    # the frames where the racket is seen (the last 2 before contact are blurred and left out)
    if ev["loaded"] is not None and kps:
        lag = []
        for g in range(ev["loaded"], impact - 1):
            k = kps.get(str(g))
            e, w = img[g, sk["dom_elbow"]], img[g, sk["dom_wrist"]]
            if k is None or not (np.isfinite(e).all() and np.isfinite(w).all()):
                continue
            k = np.asarray(k, float)
            d, fa = k[0] - k[2], w - e
            c = float(fa @ d / (np.linalg.norm(fa) * np.linalg.norm(d) + 1e-9))
            lag.append((math.degrees(math.acos(np.clip(c, -1, 1))), g))
        if lag:                     # one sharp reading is enough; the reliability test judges the noise
            a, g = min(lag)
            s["racket_lag_deg"], s["t_racket_lag"] = round(a, 1), round((g - impact) / fps, 3)
    for p in ("takeback", "loaded", "acceleration"):
        if ev[p] is not None:
            s[f"t_{p}"] = round((impact - ev[p]) / fps, 3)
    if ev["finish"] is not None:
        s["t_finish"] = round((ev["finish"] - impact) / fps, 3)
    if ev["takeback"] is not None and ev["loaded"] is not None:
        s["dur_preparation"] = round((ev["loaded"] - ev["takeback"]) / fps, 3)
    if ev["loaded"] is not None:
        s["dur_forward"] = round((impact - ev["loaded"]) / fps, 3)
        if s.get("dur_preparation"):
            s["tempo_ratio"] = round(s["dur_preparation"] / max(s["dur_forward"], 1e-3), 2)
    if (context or {}).get("head_motion_cm") is not None:
        s["head_motion_cm"] = round(float(context["head_motion_cm"]), 1)
    if height_m:
        ha = head_after_impact(body, sk, impact, fps)
        if ha is not None:
            s["head_still_after_cm"] = round(ha * height_m * 100, 1)
            # repeatability: the same with the contact 1-2 frames either side (it is known to ±1 frame)
            near = [head_after_impact(body, sk, g, fps) for g in (impact - 2, impact - 1, impact + 1, impact + 2)]
            near = [x * height_m * 100 for x in near if x is not None]
            if len(near) >= 2:
                out.setdefault("jitter", {})["stroke.head_still_after_cm"] = round(
                    float(np.median(np.abs(np.asarray(near) - s["head_still_after_cm"]))), 2)
    if ev["takeback"] is not None and opp is not None:
        s["takeback_after_opp"] = round((ev["takeback"] - opp) / fps, 3)
    if ev["takeback"] is not None and bounce is not None:
        s["takeback_vs_bounce"] = round((ev["takeback"] - bounce) / fps, 3)
    if ev["takeback"] is not None and bm.get("net_frame") is not None:
        s["takeback_vs_net"] = round((ev["takeback"] - bm["net_frame"]) / fps, 3)
    if bm.get("apex_frame") is not None:
        s["contact_vs_top"] = round((impact - bm["apex_frame"]) / fps, 3)
        # 06-12 (#184): its noise, which moving the phases' instants cannot show (neither the contact nor the top
        # moves with them): the contact known to ±1-2 frames (median 1.5) and the top from the fit's own error
        if bm.get("apex_sd_s") is not None:
            out.setdefault("jitter", {})["stroke.contact_vs_top"] = round(
                float(np.hypot(1.5 / fps, bm["apex_sd_s"])), 3)
        if ev["loaded"] is not None:
            s["loaded_vs_top"] = round((ev["loaded"] - bm["apex_frame"]) / fps, 3)
    for k in ("contact_height_m", "apex_height_m", "bounce_to_apex_s"):
        if bm.get(k) is not None:
            s[k] = bm[k]
    dw, dsh = body[:, sk["dom_wrist"]], body[:, sk["dom_shoulder"]]
    if ev["takeback"] is not None and ev["loaded"] is not None and ev["loaded"] > ev["takeback"]:
        seg = dw[ev["takeback"]:ev["loaded"] + 1]
        seg = seg[np.isfinite(seg).all(axis=1)]
        if len(seg) > 1:
            s["takeback_path"] = _pct(np.sum(np.linalg.norm(np.diff(seg, axis=0), axis=1)))
        rel = (dw[ev["takeback"]:ev["loaded"] + 1, 1] - dsh[ev["takeback"]:ev["loaded"] + 1, 1])
        if np.isfinite(rel).any():
            s["takeback_peak_vs_shoulder"] = _pct(np.nanmax(rel))
    k = max(1, int(round(0.1 * fps)))
    a = impact - k
    if a >= 0 and np.isfinite(dw[[a, impact]]).all():
        dv = dw[impact] - dw[a]
        s["swing_low_to_high"] = _deg(math.degrees(math.atan2(dv[1], abs(dv[0]) + 1e-9)))
    k2 = max(1, int(round(0.15 * fps)))
    if impact + k2 < T and np.isfinite(dw[[impact, impact + k2], 1]).all():
        s["swing_rise_after"] = _pct(dw[impact + k2, 1] - dw[impact, 1])
    if ev["loaded"] is not None and ev["acceleration"] is not None and np.isfinite(dw[[ev["loaded"], ev["acceleration"]], 1]).all():
        s["wrist_drop"] = _pct(dw[ev["loaded"], 1] - dw[ev["acceleration"], 1])
    if split_hop is not None:
        s["split_hop"] = _pct(split_hop)
    lo = ev["takeback"] if ev["takeback"] is not None else max(0, impact - int(0.8 * fps))
    for key, sig in (("t_max_shoulder_turn", sh), ("t_max_hip_turn", hp)):
        w = sig[lo:impact + 1]
        if np.isfinite(w).sum() >= 3:
            s[key] = round((impact - (lo + int(np.nanargmax(w)))) / fps, 3)
    if ev["loaded"] is not None and bounce is not None:
        s["loaded_vs_bounce"] = round((ev["loaded"] - bounce) / fps, 3)
    # early opening (energy leak): the hips should start unwinding before the shoulders
    if s.get("t_max_shoulder_turn") is not None and s.get("t_max_hip_turn") is not None:
        s["shoulders_open_first"] = round(s["t_max_shoulder_turn"] - s["t_max_hip_turn"], 3)
    if ev["acceleration"] is not None and bounce is not None:
        s["acceleration_vs_bounce"] = round((ev["acceleration"] - bounce) / fps, 3)
    # shoulder brake: in the kinetic chain the trunk slows down before contact and passes its speed to
    # the arm. Speed of the shoulder-line turn at contact against its peak in the forward swing.
    if ev["loaded"] is not None and impact - ev["loaded"] >= 3:
        from .kinematics import smooth
        w = np.abs(np.gradient(smooth(sh, fps, 0.06))) * fps
        seg = w[ev["loaded"]:impact + 1]
        if np.isfinite(seg).sum() >= 3 and np.isfinite(w[impact]) and np.nanmax(seg) > 30:   # ≥ 30 °/s: it did turn
            s["shoulder_brake"] = round(100 * (1 - float(w[impact]) / float(np.nanmax(seg))), 0)
    # leg drive ("sit down and come up") and weight transfer, from the postures already measured
    ph_ = out["phases"]
    lows = [ph_.get(p, {}).get("hip_height") for p in ("loaded", "acceleration")]
    lows = [x for x in lows if x is not None]
    if lows and ph_.get("impact", {}).get("hip_height") is not None:
        s["hip_rise"] = round(ph_["impact"]["hip_height"] - min(lows), 1)
    if ph_.get("loaded", {}).get("com_over_feet") is not None and ph_.get("impact", {}).get("com_over_feet") is not None:
        s["weight_shift"] = round(ph_["impact"]["com_over_feet"] - ph_["loaded"]["com_over_feet"], 2)
    if ev["loaded"] is not None:                 # how long the hand stays (almost) still at the end of the backswing
        pz = loaded_pause(dw, fps, ev["loaded"], ev["takeback"], impact)
        if pz is not None:
            s["pause_at_loaded"] = pz
    # racket: hand position on the handle and relative speed of the tip around the blur
    if kps:
        ratios, tips = [], {}
        for key, k in kps.items():
            f = int(key)
            if not 0 <= f < T:
                continue
            k = np.asarray(k, float)
            tips[f] = k[0]
            w = img[f, sk["dom_wrist"]]
            L = np.linalg.norm(k[0] - k[2])
            if np.isfinite(w).all() and L > 0.08 * scale[f]:               # racket seen long, not end-on
                ratios.append(np.linalg.norm(w - k[2]) / L)
        if len(ratios) >= 3:
            s["hand_on_handle"] = _pct(float(np.median(ratios)))
        before = [f for f in tips if impact - int(0.25 * fps) <= f < impact]
        after = [f for f in tips if impact < f <= impact + int(0.25 * fps)]
        if before and after:
            f0, f1 = max(before), min(after)
            d = np.linalg.norm(tips[f1] - tips[f0]) / np.mean(scale[[f0, f1]])
            s["racket_speed_rel"] = round(float(d / ((f1 - f0) / fps)), 2)
    s = {k: v for k, v in s.items() if v is not None}
    out["stroke"] = s
    # classes
    c = out["classes"]
    fin = ev["finish"]
    if fin is not None:
        fc = finish_class(body, sk, fin, out["phases"].get("finish", {}), stroke)
        if fc:
            c["finish"] = fc
    if bm.get("contact_phase"):                         # takes the ball rising / at the top / dropping
        c["ball_phase"] = {"subiendo": "bola subiendo", "arriba": "bola arriba", "cayendo": "bola cayendo"}[bm["contact_phase"]]
    lh = s.get("swing_low_to_high")
    if lh is not None:                    # the swing path just before contact says the spin she gives
        c["swing"] = "liftado (de abajo arriba)" if lh > 20 else "cortado (de arriba abajo)" if lh < -5 else "plano"
    e = out["phases"].get("impact", {}).get("elbow_dom")
    if e is not None:
        c["arm"] = "brazo recto" if e >= 150 else "doble flexión" if e < 135 else "intermedio"
    tp = s.get("takeback_path")
    ld = out["phases"].get("loaded", {})
    if tp is not None:
        hi = s.get("takeback_peak_vs_shoulder", -99)
        c["takeback"] = ("compacta" if tp < 35 else "en bucle alto" if hi > 5 else "amplia")
        # the three ways coaches name the backswing: a continuous loop, a «false loop» (the racket goes
        # up and stops there before the swing) or straight back (the hand never rises near the shoulder)
        pz = s.get("pause_at_loaded")
        if hi < -5:
            c["takeback_loop"] = "recto atrás"
        elif pz is not None:
            c["takeback_loop"] = "loop falso (para arriba)" if pz >= LOOP_PAUSE_S else "bucle continuo"
    if ld.get("face_tilt") is not None and ld["face_tilt"] > 45 and ld.get("racket_head_vs_wrist", 0) > 0:
        c["takeback_face"] = "cara al suelo (pat the dog)"
    elif ld.get("face_tilt") is not None:
        c["takeback_face"] = "cara cerrada" if ld["face_tilt"] > 10 else "cara abierta" if ld["face_tilt"] < -10 else "cara vertical"
    if ld.get("racket_head_lateral") is not None:      # the WTA/ATP debate: racket beside the body or behind the back
        v = ld["racket_head_lateral"]
        c["racket_plane"] = "al lado del cuerpo" if v > 5 else "por detrás de la espalda" if v < -2 else "a la altura del hombro"
    if ld.get("tip_points_to"):        # #100: where the tip points at the end of the backswing (3D estimate)
        c["tip_points_to"] = ld["tip_points_to"]
    fn = out["phases"].get("finish", {})
    if fn.get("hands_apart") is not None:      # the free hand catches the racket at the finish (wrists close)
        c["catch_racket"] = True if fn["hands_apart"] < 15 else False if fn["hands_apart"] > 25 else None
        if c["catch_racket"] is None:
            del c["catch_racket"]
    if fn.get("shoulder_abd_dom") is not None and fn.get("elbow_dom") is not None:
        c["finish_3x90"] = bool(abs(fn["shoulder_abd_dom"] - 90) <= 25 and abs(fn["elbow_dom"] - 90) <= 30)
    rd = out["phases"].get("ready", {})
    if "hands_apart" in rd:
        # wrists, not hands: with the free hand on the throat the two wrists are a grip-to-throat length
        # apart (≈ 25-35 cm, 14-19 % of a 1.8 m player). Clear below 15 % / above 25 %; in between, the
        # racket keypoints decide (free wrist next to the throat) or the class is not given.
        ha = rd["hands_apart"]
        # over the whole waiting position (ready → start of the preparation), not one frame: the median
        # wrist distance, and the racket throat wherever it is detected in that time
        fr = ev["ready"]
        if fr is not None:
            end = ev["takeback"] if ev["takeback"] is not None and ev["takeback"] > fr else min(T - 1, fr + int(0.3 * fps))
            win = range(max(0, fr - int(0.1 * fps)), end + 1)
            d_w = [float(np.linalg.norm(img[g, sk["dom_wrist"]] - img[g, sk["non_wrist"]]) / scale[g] * 100) for g in win
                   if np.isfinite(img[g, [sk["dom_wrist"], sk["non_wrist"]]]).all()]
            if len(d_w) >= 3:
                ha = float(np.median(d_w))
        if ha < 15:
            c["ready_hands"] = "dos manos en la raqueta"
        elif ha > 25:
            c["ready_hands"] = "mano libre separada"
        elif fr is not None and kps:
            d_t = [float(np.linalg.norm(np.asarray(kps[str(g)][1], float) - img[g, sk["non_wrist"]])) / float(scale[g]) * 100
                   for g in win if str(g) in kps and kps[str(g)] is not None and np.isfinite(img[g, sk["non_wrist"]]).all()]
            if d_t:
                c["ready_hands"] = "dos manos en la raqueta" if float(np.median(d_t)) < 10 else "mano libre separada"
    if H is not None:
        from .footwork import feet_track
        fw = footwork(img, sk, H, scale, fps, impact, opp, ev["ready"] if (context or {}).get("split") else None,
                      ev["finish"], ev["loaded"], (context or {}).get("surface", ""), (context or {}).get("next_opp"), stroke,
                      foot_points=fk)
        out["footwork"] = fw
        # does she turn while she is still moving? (coaches: "turn while running")
        appr = fw.get("approach_steps") or []
        if appr and out["stroke"].get("t_takeback") is not None:
            out["stroke"]["takeback_vs_first_step"] = round(-out["stroke"]["t_takeback"] - appr[0]["t_start"], 3)
        # the last support against the bounce, and the end of the backswing against that support
        # (coaches: "last support firm near the bounce", "run turned, loop in the last steps")
        lp = fw.get("last_plant_before_impact_s")
        if lp is not None and bounce is not None:
            out["stroke"]["last_plant_vs_bounce"] = round(-lp - (bounce - impact) / fps, 3)
        if lp is not None and out["stroke"].get("t_loaded") is not None:
            out["stroke"]["loaded_vs_last_plant"] = round(lp - out["stroke"]["t_loaded"], 3)
        fv = fw.get("forward_speed_at_impact_mps")
        if fv is not None:                   # hitting while moving back (towards her baseline) or not
            c["back_at_impact"] = fv < -BACK_AT_IMPACT_MPS
        if fw.get("movement"):
            c["movement"] = fw["movement"]
        # feet_at_impact is kept in the footwork data but not used as a class: at 50 fps the ankle
        # keypoints jitter enough to look like a moving foot (user's PC: 8 of 10 "no foot still")
        ft = feet_track(img, sk, H, fk)               # ground contacts with heels and toes, else the ankles
        for p in ("loaded", "impact"):
            f = ev[p]
            if f is not None and np.isfinite(ft[f]).all():
                kind, ang = stance_class(ft[f, 0], ft[f, 1], stroke, sk.dom_sign)
                c[f"stance_{p}"] = kind
                out["phases"][p]["stance_angle"] = ang
                out["phases"][p]["base_m"] = round(float(np.linalg.norm(ft[f, 0] - ft[f, 1])), 2)
        if fw.get("moves_to_net"):
            c["approach"] = True
        if fw.get("move_direction"):
            c["move_direction"] = fw["move_direction"]
        # the main kind of step on the way to the ball (adjustment steps aside) and the first step back
        ks = [x["kind"] for x in fw.get("approach_steps") or [] if x["kind"] != "ajuste"]
        if ks:
            c["approach_main"] = max(dict.fromkeys(ks), key=ks.count)
        elif fw.get("approach_pattern"):
            c["approach_main"] = "sin pasos"
        if fw.get("recovery_first_step"):
            c["recovery_first_step"] = fw["recovery_first_step"]
    if context:
        c.update(situation(out, context.get("court_pos"), context.get("displacement"), context.get("t_avail"),
                           context.get("contact_h"), sk.dom_sign))
        if context.get("shot_direction") and c.get("court_side") == "lado de su revés" and stroke == "forehand":
            c["shot_type"] = "invertida cruzada" if context["shot_direction"] == "cruzada" else "invertida paralela" \
                if context["shot_direction"] == "paralela" else "invertida al centro"
        elif context.get("shot_direction"):
            c["shot_type"] = context["shot_direction"]
        # going around the ball: a forehand hit from her backhand side (inside-out / inside-in)
        if stroke == "forehand" and c.get("court_side") == "lado de su revés":
            c["around_ball"] = True
        if context.get("return") is not None:
            c["play"] = "resto" if context["return"] else "inicio del punto"      # refined later with its shot number
        from .situations import groundstroke_swing
        ct = contact_type(context.get("bounce_to_impact"), context.get("contact_h"), context.get("ball_hit"),
                          context.get("court_pos"), context.get("ball_gap_pre"), context.get("ball_seen_pre"),
                          groundstroke_swing(c, out["phases"].get("finish", {}).get("wrist_dom_vs_shoulder")))
        if ct:
            c["contact_type"] = ct
        # role of the stance (Martin et al. 2021): open attacking / open defensive / neutral attacking
        st_ = c.get("stance_impact")
        if st_:
            fast_run = c.get("movement") in ("en carrera", "deslizando") or c.get("intent") == "defensa"
            c["stance_role"] = (f"{st_} defensivo" if st_ in ("abierto", "semiabierto") and fast_run else
                                f"{st_} de ataque" if c.get("intent") == "ataque" or st_ in ("neutro", "cerrado") else
                                f"{st_} neutro")
    from .situations import drop_groundstroke_only
    drop_groundstroke_only(stroke, c)               # 06-12 (M6): a serve or a smash is not topspin, slice or a volley
    if feet_check:
        out["feet_check"] = feet_check
    return out


def flatten(tech: dict) -> dict:
    """{"loaded.shoulder_turn": 85.0, "stroke.dur_forward": 0.31, "footwork.steps_to_impact": 4, ...}
    (numbers only), for the statistics of the model."""
    out = {}
    for p, d in (tech.get("phases") or {}).items():
        for k, v in d.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                out[f"{p}.{k}"] = v
    for k, v in (tech.get("stroke") or {}).items():
        out[f"stroke.{k}"] = v
    for k, v in (tech.get("footwork") or {}).items():
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            out[f"footwork.{k}"] = v
    return out
