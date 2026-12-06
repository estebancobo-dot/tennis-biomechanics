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


def _serve(t, k=1, n=1, side="near", outcome=None):
    return {"match_time_s": t, "shot_in_point": k, "shots_in_point": n, "side": side, "stroke": "overhead",
            "outcome": outcome, "technique": {"classes": {}}}


def _reading(t, games=(2, 1), points=("15", "0")):
    return {"t": t, "games": list(games), "points": list(points)}


def test_her_first_and_second_serve_from_her_serves_and_the_scoreboard():
    """#224: a serve 12 s after another of hers, at the same end, with the same score read at both, is her second serve
    (and the one before her first); the serve after a played one starts a new point (first serve); a different score
    read at both is a first serve; with no fresh reading (the stroke's own score can be 40 s old) nothing is said."""
    from tennisbio.rally_links import serve_order

    a, b = _serve(100.0, outcome="out"), _serve(112.0, k=2, n=2)            # a fault, then her second serve
    c = _serve(140.0, outcome="rally")                                       # next point (different score): first
    d = _serve(170.0)                                                        # after a played serve: first
    e = _serve(195.0)                                                        # 25 s after d, but no reading near it
    rd = [_reading(98.0), _reading(110.0), _reading(138.5, points=("30", "0")), _reading(168.0, points=("40", "0"))]
    assert serve_order([e, d, c, b, a], rd) == 4
    cl = [s["technique"]["classes"].get("serve_order") for s in (a, b, c, d, e)]
    assert cl == ["primer saque", "segundo saque", "primer saque", "primer saque", None]
    assert serve_order([a, b, c, d, e], rd) == 0                             # never overwritten


def test_no_second_serve_from_a_stale_score_another_end_or_a_smash():
    """The same score only counts when read at each serve: two first serves 25 s apart with one old reading are not a
    fault and a second serve; nor two serves at different ends, nor a smash (her third hit of the point)."""
    from tennisbio.rally_links import serve_order

    a, b = _serve(100.0, outcome="out"), _serve(125.0)
    assert serve_order([a, b], [_reading(97.0)]) == 0                        # read 28 s before b: not fresh
    a, b = _serve(100.0, outcome="out"), _serve(112.0, side="far")
    assert serve_order([a, b], [_reading(98.0), _reading(110.0)]) == 0
    a, b = _serve(100.0, outcome="out"), {**_serve(112.0, k=3, n=3)}
    assert serve_order([a, b], [_reading(98.0), _reading(110.0)]) == 0


def test_a_serve_fault_keeps_its_outcome_when_her_second_serve_follows():
    """#244 with #224: her serve read «out» followed 12 s later by her second serve in the same camera shot was a fault:
    its «out» stands (a later serve is no evidence the point went on); followed by her smash 2.5 s later it was not."""
    from tennisbio.rally_links import rally_went_on

    a, b = _serve(100.0, k=1, n=2, outcome="out"), _serve(112.0, k=2, n=2)
    assert rally_went_on([a, b]) == 0 and a["outcome"] == "out"
    a, b = _serve(100.0, k=1, n=2, outcome="out"), _serve(102.5, k=2, n=2)  # a smash after a lob, sooner than 4 s
    assert rally_went_on([a, b]) == 1 and a["outcome"] == "rally"


def test_the_serve_order_is_a_situation_audited_and_told():
    """The class is a situation of her serve (first or second) with its label and phase; the audit item judges the
    share of second serves; the serve's spin is told as not measurable."""
    from tennisbio.audit import PETITIONS, serve_order_item
    from tennisbio.explain import CLASS_PHASE, CLASS_TEXT, NOT_MEASURABLE
    from tennisbio.model import CLASS_KEYS, FACTORS

    assert "serve_order" in CLASS_KEYS and FACTORS["serve_order"][1] == ["primer saque", "segundo saque"]
    assert "serve_order" in CLASS_TEXT and CLASS_PHASE["serve_order"] == "ready"
    assert any(x.startswith("Tipo de saque (plano, cortado o liftado)") for x in NOT_MEASURABLE)

    def sv(v):
        return {"stroke": "overhead", "technique": {"classes": {"serve_order": v}}}
    it = serve_order_item([sv("primer saque")] * 30 + [sv("segundo saque")] * 10 + [sv(None)] * 5)
    assert it["status"] == "ok" and re.search(PETITIONS[224], it["name"])
    assert "40 de 45 saques con su orden: 30 primeros y 10 segundos (25% segundos" in it["detail"]
    assert serve_order_item([sv("segundo saque")] * 30)["status"] == "aviso"
    assert serve_order_item([sv("primer saque")] * 5)["status"] == "pocos datos"


def test_the_time_between_points_before_her_first_serve():
    """#198: from the last hit of anybody before her first serve (her own serve's hit, within 1 s, is not it); only
    5-60 s (shorter: the same point; longer: a change of ends or the camera away); second serves get nothing."""
    from tennisbio.rally_links import time_before_serve

    def fs(t, order="primer saque"):
        return {**_serve(t), "technique": {"classes": {"serve_order": order}}, "metrics": {}}

    a, b, c, d = fs(100.0), fs(200.0), fs(300.0), fs(400.0, "segundo saque")
    hits = [{"t": 78.4}, {"t": 99.8}, {"t": 120.0}, {"t": 196.0}, {"t": 230.0}, {"t": 390.0}]
    assert time_before_serve([a, b, c, d], hits) == 1
    assert a["metrics"]["time_before_serve_s"] == 21.6
    assert "time_before_serve_s" not in b["metrics"]            # 4 s: the same point
    assert "time_before_serve_s" not in c["metrics"]            # 70 s: a change of ends or the camera away
    assert "time_before_serve_s" not in d["metrics"]
    assert time_before_serve([a], [{"t": 90.0}]) == 0 and a["metrics"]["time_before_serve_s"] == 21.6


def test_the_time_between_points_is_a_serve_metric_compared_under_pressure():
    """The serve report shows it (and the far end too: it is a time, not a pose); the audit compares it with and
    without pressure only beyond the bootstrap uncertainty of the difference of medians."""
    import yaml

    from tennisbio.audit import PETITIONS, between_points_item
    from tennisbio.findings import MEANING
    from tennisbio.report import FAR_OK, METRICS

    assert METRICS["pause"][-1] == "time_before_serve_s" and "pause" in FAR_OK and "pause" in MEANING
    assert "pause" in yaml.safe_load(open("config/strokes/overhead.yaml", encoding="utf-8"))["report_metrics"]

    def sv(t, p):
        return {"metrics": {"time_before_serve_s": t}, "score": {"pressure": p}}
    calm = [sv(18.0 + 0.1 * i, False) for i in range(20)]
    tense = [sv(24.0 + 0.1 * i, True) for i in range(15)]
    it = between_points_item(calm + tense)
    assert it["status"] == "ok" and re.search(PETITIONS[198], it["name"])
    assert "20 sin presión y 15 con presión" in it["detail"] and "se toma más tiempo" in it["detail"]
    same = between_points_item(calm + [sv(18.0 + 0.1 * i, True) for i in range(20)])
    assert "ninguna diferencia más allá de la incertidumbre" in same["detail"]
    assert between_points_item(calm)["status"] == "pocos datos"


def test_the_strongest_evidence_decides_her_serve_order_and_its_rule_is_kept():
    """informe_16 (5 % second serves): a fault the opponent hit back reads «rally»; the same score read at both serves
    says second serve before the ball does. A shot of hers in between says the point was played. With no reading, her
    serve 4-12 s after another at the same end is her second (an ace before it is not a fault)."""
    from tennisbio.rally_links import serve_order

    a, b = _serve(100.0, outcome="rally"), _serve(112.0, k=2, n=2)          # returned fault, then her second serve
    assert serve_order([a, b], [_reading(98.0), _reading(110.0)]) == 2
    assert b["technique"]["classes"]["serve_order"] == "segundo saque" and b["serve_order_rule"] == "mismo marcador"
    a, b = _serve(100.0, outcome="out"), _serve(110.0)
    fh = {"match_time_s": 103.0, "stroke": "forehand", "shot_in_point": 3, "side": "near"}
    assert serve_order([a, fh, b]) == 1                                      # she played the point in between
    assert b["technique"]["classes"]["serve_order"] == "primer saque" and b["serve_order_rule"] == "jugó el punto"
    a, b = _serve(100.0, outcome="net"), _serve(108.0, k=2, n=2)            # no reading: the gap alone
    assert serve_order([a, b]) == 2 and b["serve_order_rule"] == "intervalo corto"
    assert [s["technique"]["classes"]["serve_order"] for s in (a, b)] == ["primer saque", "segundo saque"]
    a, b = _serve(100.0, outcome="winner"), _serve(108.0)                   # an ace is no fault
    assert serve_order([a, b]) == 1 and b["technique"]["classes"]["serve_order"] == "primer saque"
    a, b = _serve(100.0, outcome="net"), _serve(115.0)                      # longer than 12 s, nothing else known
    assert serve_order([a, b]) == 0
    a, b, c = _serve(100.0, outcome="net"), _serve(108.0, outcome="net"), _serve(116.0)  # never a third serve
    assert serve_order([a, b, c]) == 2 and "serve_order" not in c["technique"]["classes"]


def test_the_gaps_between_her_serves_and_the_rules_are_in_the_audit():
    from tennisbio.audit import serve_order_item
    from tennisbio.rally_links import serve_gaps

    fh = {"match_time_s": 123.0, "stroke": "forehand", "shot_in_point": 3, "side": "near"}
    rows = [_serve(100.0), _serve(108.0), _serve(120.0), fh, _serve(140.0), _serve(150.0, side="far"), _serve(190.0)]
    assert serve_gaps(rows) == [8.0, 12.0]                 # 120→140 has her shot, 140→150 changes end, 150→190 > 30 s
    sv = [{"stroke": "overhead", "serve_order_rule": "intervalo corto",
           "technique": {"classes": {"serve_order": "segundo saque"}}}] * 3
    it = serve_order_item(sv + [{"stroke": "overhead", "technique": {"classes": {"serve_order": "primer saque"}}}] * 30,
                          [8.0, 9.0, 25.0])
    assert "intervalo corto 3" in it["detail"] and "2 a ≤12 s y 1 a más" in it["detail"]
