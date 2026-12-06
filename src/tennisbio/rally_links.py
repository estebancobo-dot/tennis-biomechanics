"""#176 (Uzu 2009): after her stroke, the new split step at the opponent's next hit.

Her window ends ~1.4 s after her impact, often before that split step lands, but her next shot of the same
point has it as its own phase 1 (the split step landing around the opponent's hit, phases.py). So the
recovery of one stroke is read in the next one: no new video, no new pose.

Only strokes followed by her next shot of the same point are linked: the next one's shot number in the
point (counted from her hits in the cheap pass, stages._rally_position) is one more, the point has the
same number of her hits, it comes 0.8-6 s later, and its window holds the opponent's hit in between
(time available known, at least 0.3 s after her stroke). The timings are given only when that split
step was seen: a missing hop can also be ankles not seen, so no "share of strokes with a split step" is
given from here (it would count hidden feet as no split step).
"""
from __future__ import annotations

GAP_S = (0.8, 6.0)
KEYS = ("split_again_vs_opp_s", "split_again_after_impact_s")


def _num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def split_again(rows: list[dict]) -> int:
    """rows: one match's strokes, every stroke type (as in strokes.json). The stroke's footwork gets, never
    overwritten, from her next shot's split step:
      split_again_vs_opp_s: its landing against the opponent's next hit (s, + after the hit);
      split_again_after_impact_s: from her impact to that landing (s): how long until she is ready again.
    Both are the next stroke's own split measure, so they carry its neighbouring-frame noise
    (technique.jitter, judged by reliability.assess like any measure). Returns how many strokes got them."""
    by = sorted((r for r in rows if r.get("side", "near") != "far" and _num(r.get("shot_in_point"))
                 and _num(r.get("match_time_s"))), key=lambda r: r["match_time_s"])
    n = 0
    for a, b in zip(by, by[1:]):
        dt = b["match_time_s"] - a["match_time_s"]
        if b["shot_in_point"] != a["shot_in_point"] + 1 or b.get("shots_in_point") != a.get("shots_in_point") \
                or not GAP_S[0] < dt < GAP_S[1]:
            continue
        ta = (b.get("metrics") or {}).get("time_available_s")
        if not _num(ta) or dt - ta < 0.3:            # the opponent's hit unknown, or not after her stroke
            continue
        if ((b.get("phases") or {}).get("ready") or {}).get("method") != "split_step_landing":
            continue
        tb = b.get("technique") or {}
        land = (tb.get("footwork") or {}).get("split_landing_vs_opp_s")
        if not _num(land):
            continue
        ta_ = a.setdefault("technique", {})
        fw = ta_.setdefault("footwork", {})
        if any(k in fw for k in KEYS):
            continue
        fw["split_again_vs_opp_s"] = land
        fw["split_again_after_impact_s"] = round(dt - ta + land, 3)
        jb = (tb.get("jitter") or {}).get("footwork.split_landing_vs_opp_s")
        if _num(jb):
            ja = ta_.setdefault("jitter", {})
            for k in KEYS:
                ja.setdefault(f"footwork.{k}", jb)
        n += 1
    return n
