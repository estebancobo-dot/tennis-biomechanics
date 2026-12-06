"""What happened with the shot: out, into the net, probable winner, or the rally went on.

Decided from the ball (where it bounced, whether it crossed the net, whether the opponent hit it
back) and from the match context (impact sounds after it, the end of the main-camera shot). When
the evidence is not clear the outcome stays unknown rather than guessed.
"""
import numpy as np

OUTCOMES_ES = {"out": "error (fuera)", "net": "error (red)", "winner": "no devuelta (ganador o error forzado)", "rally": "sigue"}


def crossed_net(ball: np.ndarray | None, impact: int, fps: float, net_y: float, side="near",
                within_s=1.0, margin_px=6.0, after_s=0.12) -> bool | None:
    """Did her shot get past the net in the image? True when seen beyond it; False only when the ball is still seen
    after its closest approach to the net (it came back or stayed short, at least after_s and 3 detections); None
    when the ball is barely seen or the track ends on its way to the net. 06-12 (#244, informe_17): a track lost on
    the way (a fast ball, small beyond the net) was read «net» and 16 of the 21 errors that disagreed with the
    scoreboard were «net» on points she won: a ball not seen is not a ball in the net."""
    if ball is None:
        return None
    seg = ball[impact + 1:impact + 1 + int(within_s * fps), 1]
    seg = seg[np.isfinite(seg)]
    if len(seg) < max(3, int(0.2 * fps)):
        return None
    if (seg < net_y - margin_px).any() if side == "near" else (seg > net_y + margin_px).any():
        return True
    k = int(np.argmin(seg)) if side == "near" else int(np.argmax(seg))      # its closest approach to the net
    return False if len(seg) - 1 - k >= max(3, int(round(after_s * fps))) else None


# what decided the outcome (stroke «outcome_by»): the M7 comparison with F3Set says which reading fails
BY = {"bounce_out": "bote fuera", "net": "la bola no pasa la red", "opp_hit": "golpe de la rival",
      "sound": "sonido de golpe después", "not_returned": "bote dentro y el punto acaba sin sonido"}


def shot_outcome(impact_t: float, shot_in: bool | None, shot_bounce_t: float | None, opp_return_t: float | None,
                 onsets: np.ndarray, shot_end_t: float | None, crossed: bool | None,
                 return_window=(0.35, 2.6), end_s=5.0, why: dict | None = None) -> str | None:
    """'out' | 'net' | 'winner' | 'rally' | None (unknown).

    onsets: impact-like sound times of the match (s); shot_end_t: end of the main-camera shot
    that contains the stroke (a cut usually means the point is over). why: filled with what decided it
    (why["by"], a key of BY), so a wrong outcome is traced to its reading."""
    why = {} if why is None else why

    def by(k, v):
        why["by"] = k
        return v

    if shot_in is False:
        return by("bounce_out", "out")
    onsets = np.asarray(onsets, float)
    after = onsets[(onsets > impact_t + 0.3) & (onsets < impact_t + end_s)]
    point_over = (shot_end_t is not None and shot_end_t - impact_t < end_s) or len(after) == 0
    if crossed is False and shot_bounce_t is None:
        return by("net", "net") if point_over else None
    if opp_return_t is not None:
        return by("opp_hit", "rally")
    lo, hi = impact_t + return_window[0], impact_t + return_window[1]
    sounds = onsets[(onsets > lo) & (onsets < hi)]
    if shot_bounce_t is not None:              # the bounce of her own ball also makes a sound
        sounds = sounds[np.abs(sounds - shot_bounce_t) > 0.15]
    if len(sounds):
        return by("sound", "rally")
    if shot_in is True and point_over:
        return by("not_returned", "winner")
    return None
