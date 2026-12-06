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

#244 (M7): the same link checks the outcome read from the ball. A shot of hers followed by another confirmed shot of
hers in the same point did not end it, whatever the ball seemed to say (a bounce read out, the net seen in the way):
its «out», «net» or «winner» becomes «rally» and the ball's reading stays in outcome_ball. A serve followed by another
serve of hers is no evidence: a fault and her second serve, or the next point in the same camera shot.

#224: her first or second serve, from her serves themselves (serve_order).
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


POINT_S = 15.0
ENDS = ("out", "net", "winner")


def rally_went_on(rows: list[dict]) -> int:
    """rows: one match's strokes, every stroke type. A stroke whose outcome ends the point (out, net, winner) while a
    later confirmed stroke of hers is in the same point (same side, same number of her hits in the point, a higher shot
    number, 0.8-15 s later) gets outcome «rally»; the ball's reading is kept in outcome_ball (never lost, never
    corrected twice). Returns how many were corrected."""
    pts = [r for r in rows if _num(r.get("shot_in_point")) and _num(r.get("match_time_s"))]
    n = 0
    for a in pts:
        if a.get("outcome") not in ENDS or "outcome_ball" in a:
            continue
        side = a.get("side", "near")
        if any(b is not a and b.get("side", "near") == side and b.get("shots_in_point") == a.get("shots_in_point")
               and b["shot_in_point"] > a["shot_in_point"] and 0.8 < b["match_time_s"] - a["match_time_s"] < POINT_S
               and not _later_serve(a, b)                # her serve after it: a new point or her second serve
               for b in pts):
            a["outcome_ball"], a["outcome"] = a["outcome"], "rally"
            n += 1
    return n


SERVE_GAP_S = (4.0, 30.0)
FRESH_S = 6.0                       # the scoreboard is read every 5 s of main-camera play (stages.st_score)


def _is_serve(r: dict) -> bool:
    """Her serve: an overhead that is her first or second hit of the point seen (a smash comes later in the rally)."""
    k = r.get("shot_in_point")
    return r.get("stroke") == "overhead" and (not _num(k) or k <= 2)


def _later_serve(a: dict, b: dict) -> bool:
    """b, a serve of hers at least SERVE_GAP_S[0] after a (a smash after a lob comes sooner)."""
    return _is_serve(b) and b["match_time_s"] - a["match_time_s"] >= SERVE_GAP_S[0]


def _score_near(readings: list[dict], t: float):
    """(games, points) of the latest scoreboard reading at most FRESH_S before t (or 1 s after): read at that serve,
    never an old one carried over (the stroke's own score can be 40 s old)."""
    best = None
    for r in readings:
        if _num(r.get("t")) and t - FRESH_S <= r["t"] <= t + 1.0:
            best = r
    if best is None or not best.get("games") or not best.get("points"):
        return None
    return repr(best["games"]), repr(best["points"])


def serve_order(rows: list[dict], readings: list[dict] | None = None) -> int:
    """#224: her first or second serve (technique.classes.serve_order, never overwritten), from her serves in time
    order, each against the one before it (the broadcast shows no «2nd serve» banner to read):
      - the one before was played (outcome «rally» or «winner», within 2 min): this one starts a new point, a first serve;
      - 4-30 s after the one before, at the same end, with the same score read on the scoreboard at both (games and
        points, each read within 6 s of its serve), and that one not a second serve already: a fault and then her
        second serve (that one is her first);
      - a different score read at both: a first serve. Anything else stays unknown (no fresh reading, no serve before).
    readings: the match's scoreboard readings (score.json). Returns how many classes were set."""
    readings = readings or []
    serves = sorted((r for r in rows if _is_serve(r) and _num(r.get("match_time_s"))), key=lambda r: r["match_time_s"])

    def put(s, v) -> int:
        cl = s.setdefault("technique", {}).setdefault("classes", {})
        if "serve_order" in cl:
            return 0
        cl["serve_order"] = v
        return 1

    n = 0
    for prev, b in zip(serves, serves[1:]):
        dt = b["match_time_s"] - prev["match_time_s"]
        kb, kp = _score_near(readings, b["match_time_s"]), _score_near(readings, prev["match_time_s"])
        if prev.get("outcome") in ("rally", "winner") and dt <= 120:
            n += put(b, "primer saque")
        elif (SERVE_GAP_S[0] <= dt <= SERVE_GAP_S[1] and prev.get("side", "near") == b.get("side", "near")
              and kb is not None and kb == kp):
            if ((prev.get("technique") or {}).get("classes") or {}).get("serve_order") != "segundo saque":
                n += put(b, "segundo saque") + put(prev, "primer saque")
        elif kb is not None and kp is not None and kb != kp:
            n += put(b, "primer saque")
    return n


def link_all(rows: list[dict], match_dir=None) -> None:
    """The links between one match's strokes, as the report and the audit both apply them (every stroke type, before
    keeping one): #176 split_again, #244 rally_went_on, #224 serve_order (with the match's scoreboard readings)."""
    split_again(rows)
    rally_went_on(rows)
    readings = []
    if match_dir is not None:
        import json

        from . import match_files
        f = match_files.at(match_dir, "score.json")
        try:
            readings = json.loads(f.read_text(encoding="utf-8")).get("readings") or [] if f.exists() else []
        except (OSError, ValueError):     # esperado: sin marcador legible no se deduce el orden del saque
            readings = []
    serve_order(rows, readings)
