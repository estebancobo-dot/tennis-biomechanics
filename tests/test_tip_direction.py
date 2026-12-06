"""#100 (06-12): where the racket tip points at the end of the backswing (the coaches' «late hitting concept»)."""
import re

import numpy as np


def test_tip_direction_from_the_solved_axis_for_either_hand():
    """World frame X image right, Y towards the net, Z up; seen from behind, her dominant side is image right for a
    right-hander and image left for a left-hander. Between two directions nothing is named."""
    from tennisbio.racket3d import tip_points_to

    assert tip_points_to([1, 0, 0], "right") == "hacia la valla lateral"
    assert tip_points_to([-1, 0, 0], "left") == "hacia la valla lateral"
    assert tip_points_to([-1, 0, 0], "right") == "hacia el lado del revés"
    assert tip_points_to([0, -0.9, 0.3], "right") == "hacia el fondo"
    assert tip_points_to([0.2, 0.1, 0.97], "right") == "hacia el cielo"
    assert tip_points_to(np.array([0.7, -0.7, 0.14]), "right") is None
    assert tip_points_to(None) is None


def test_the_tip_is_read_where_the_face_is_seen_and_becomes_the_backswing_class():
    """racket_at gives the tip direction only on a frame seen within ±2 frames (never filled in across a gap), and the
    class of the end of the backswing takes it; label, phase and why are there, and the request's audit regex finds
    its matrix row."""
    from tennisbio.audit import PETITIONS
    from tennisbio.explain import CLASS_PHASE, CLASS_TEXT, COACH
    from tennisbio.model import CLASS_KEYS
    from tennisbio.technique import racket_at

    class Sk(dict):
        dom_sign = 1

    sk = Sk(dom_wrist=0, dom_elbow=1, nose=2, dom_shoulder=3)
    img = np.full((6, 4, 2), np.nan)
    faces = {"first": 0, "tilt": [None] * 6, "yaw": [None] * 6, "label": [None] * 6,
             "tip": ["hacia la valla lateral"] * 6, "observed": [True, False, False, False, False, False]}
    assert racket_at({}, img, sk, 1, 100.0, np.nan, faces, 0)["tip_points_to"] == "hacia la valla lateral"
    assert "tip_points_to" not in racket_at({}, img, sk, 5, 100.0, np.nan, faces, 0)     # last seen 5 frames before
    assert "tip_points_to" in CLASS_KEYS and CLASS_PHASE["tip_points_to"] == "loaded"
    assert "tip_points_to" in CLASS_TEXT and "class.tip_points_to" in COACH
    assert re.search(PETITIONS[100], "4. Raqueta, swing y empuñadura · Adónde apunta la punta al final del armado "
                                     "(valla lateral, fondo, cielo: «golpe tardío»)")
