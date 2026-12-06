"""#176 (Uzu 2009): the new split step after her stroke, read in her next shot of the same point."""
import re

from tennisbio.rally_links import split_again


def _stroke(t, k, n=4, ta=1.1, hop=True, land=0.04, jit=0.02, side="near", stroke="forehand"):
    return {"match_time_s": t, "shot_in_point": k, "shots_in_point": n, "side": side, "stroke": stroke,
            "metrics": {"time_available_s": ta},
            "phases": {"ready": {"method": "split_step_landing" if hop else "fallback_before_takeback"}},
            "technique": {"footwork": {"split_landing_vs_opp_s": land} if hop else {},
                          "jitter": {"footwork.split_landing_vs_opp_s": jit}}}


def test_the_next_split_step_is_read_in_her_next_shot_of_the_point():
    """Her forehand at 100 s, her next shot (a backhand, any type) 2.4 s later, whose opponent's hit came 1.1 s before
    it: the forehand gets the landing against that hit and the time from its impact to that landing, with the next
    stroke's own noise; the last shot of the point gets nothing."""
    a, b = _stroke(100.0, 2), _stroke(102.4, 3, stroke="backhand", land=-0.03)
    assert split_again([b, a]) == 1                                             # any order
    fw = a["technique"]["footwork"]
    assert fw["split_again_vs_opp_s"] == -0.03
    assert abs(fw["split_again_after_impact_s"] - (2.4 - 1.1 - 0.03)) < 1e-9
    assert a["technique"]["jitter"]["footwork.split_again_vs_opp_s"] == 0.02
    assert "split_again_vs_opp_s" not in b["technique"]["footwork"]


def test_no_link_across_points_gaps_far_side_or_without_the_split_seen():
    """Not her next shot of the same point (a shot number skipped, another point, too far in time), the far side, the
    opponent's hit unknown or not after her stroke, or no hop seen (hidden ankles count as unknown, never as «no
    split step»): nothing is added."""
    cases = [
        (_stroke(100.0, 2), _stroke(102.4, 4)),                       # a shot of hers in between not analysed
        (_stroke(100.0, 2), _stroke(102.4, 3, n=6)),                  # another point
        (_stroke(100.0, 2), _stroke(107.5, 3)),                       # too long after
        (_stroke(100.0, 2, side="far"), _stroke(102.4, 3, side="far")),
        (_stroke(100.0, 2), _stroke(102.4, 3, ta=None)),              # opponent's hit unknown
        (_stroke(100.0, 2), _stroke(102.4, 3, ta=2.3)),               # «opponent's hit» before her own stroke
        (_stroke(100.0, 2), _stroke(102.4, 3, hop=False)),
    ]
    for a, b in cases:
        assert split_again([a, b]) == 0
        assert "split_again_vs_opp_s" not in a["technique"]["footwork"]


def test_a_value_already_there_is_never_overwritten():
    a, b = _stroke(100.0, 2), _stroke(102.4, 3, land=0.10)
    a["technique"]["footwork"]["split_again_vs_opp_s"] = 0.01
    assert split_again([a, b]) == 0 and a["technique"]["footwork"]["split_again_vs_opp_s"] == 0.01


def test_the_new_split_step_is_taught_judged_and_audited():
    """A checkpoint of phase 8 with her value, cue, check, why and source; the time to it is judged too; the request's
    audit regex finds its taxonomy row and both measures; the matrix row is no longer «no medible»."""
    from pathlib import Path

    from tennisbio.audit import JUDGED_TOO, PETITIONS
    from tennisbio.explain import COACH, LINES
    from tennisbio.learn import CHECKS, LESSON, LESSON_CUE, TARGETS, content

    k = "footwork.split_again_vs_opp_s"
    rec = next(ph for ph in content()["phases"] if ph["id"] == "recovery")
    assert k in [c["key"] for c in rec["checkpoints"]]
    assert k in TARGETS and k in CHECKS and k in COACH and k in LESSON_CUE and k in LESSON["recovery"][1]
    assert "footwork.split_again_after_impact_s" in JUDGED_TOO
    assert {key for key, _ in LINES["recovery"]} >= {k, "footwork.split_again_after_impact_s"}
    for m in (k, "footwork.split_again_after_impact_s"):
        assert re.search(PETITIONS[176], f"Medida · {m} · fiabilidad")
    assert re.search(PETITIONS[176], "3. Pies · Nuevo split step antes del siguiente golpe de la rival")
    row = next(x for x in Path("docs/matriz_cobertura.md").read_text(encoding="utf-8").splitlines()
               if x.startswith("| Nuevo split step antes del siguiente golpe"))
    assert "| ✔ |" in row


def test_an_outcome_that_ends_the_point_becomes_rally_when_she_hits_again_in_it():
    """#244 (M7): her «out» at 100 s is followed by another confirmed shot of hers in the same point: the ball was read
    wrong there, the outcome becomes «rally» and the ball's reading is kept; her last shot of the point and a shot of
    another point keep theirs; corrected only once."""
    from tennisbio.rally_links import rally_went_on

    a = {**_stroke(100.0, 2), "outcome": "out"}
    b = {**_stroke(105.0, 4), "outcome": "net"}                 # later in the same point (one of hers in between)
    c = {**_stroke(140.0, 1, n=3), "outcome": "winner"}         # another point
    d = {**_stroke(141.5, 2, n=3, side="far"), "outcome": "out"}  # the other end: not her same point
    assert rally_went_on([b, a, c, d]) == 1
    assert a["outcome"] == "rally" and a["outcome_ball"] == "out"
    assert b["outcome"] == "net" and c["outcome"] == "winner" and d["outcome"] == "out"
    assert rally_went_on([a, b, c, d]) == 0
