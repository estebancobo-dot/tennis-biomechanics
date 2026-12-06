import json

from tennisbio.audit import _matches, audit, parse_matrix, to_markdown


def test_matrix_rows_and_names():
    rows = parse_matrix()
    assert len(rows) > 60 and {r["status"] for r in rows} <= {"✔", "◐", "○", "✘"}
    assert any("hip_height" in r["ids"] for r in rows)
    assert _matches("hip_height", "ready.hip_height") and _matches("knee_*", "loaded.knee_dom")
    assert not _matches("hip", "ready.hip_height")


def test_audit_of_a_tiny_run(tmp_path):
    d = tmp_path / "m1"
    d.mkdir()
    s = {"stroke": "forehand", "side": "near", "phases": {"impact": {"frame": 50}, "ready": {"frame": None}},
         "metrics": {"contact_height_pct": 300.0},       # impossible: must be caught
         "technique": {"classes": {"ball_speed": "lenta"}, "phases": {"impact": {"hip_height": 50.0}}, "stroke": {}},
         "face": {"loaded": {"tilt_deg": 10}}}
    (d / "strokes.json").write_text(json.dumps([s]), encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps({"probe": {"seconds": 60, "summary": {"duration_min": 4}}}), encoding="utf-8")
    res = audit([d], None)
    by = {i["name"]: i for i in res["items"]}
    assert by["Valores dentro de límites físicos"]["status"] == "falta"
    assert by["Dirección del golpe"]["status"] == "pocos datos"       # a situation now; one stroke is not enough
    assert by["Fotograma clave: espera / split step"]["status"] == "falta"
    assert by["Bola rápida / lenta"]["status"] == "pocos datos"
    assert "Auditoría" in to_markdown(res)


def test_matrix_ids_are_measures_not_broken_code_refs():
    """A matrix id written as module.name is read as a code reference: it must exist, or the measure is
    never matched (it happened with footwork.crossover_steps)."""
    from tennisbio.audit import _code_ref, parse_matrix
    bad = [(r["element"], i) for r in parse_matrix() for i in r["ids"] if _code_ref(i) is False]
    assert not bad, bad


def test_head_after_impact_is_in_the_matrix_and_the_audit_checks_it(tmp_path):
    """«Cabeza quieta tras el impacto» (propuesta 3 de Olivari) is marked in the matrix with its key, the
    report knows how to show it («Aprende», with its why) and the audit finds it in the strokes."""
    from tennisbio.audit import planned_keys
    from tennisbio.explain import COACH

    row = next(r for r in parse_matrix() if r["element"] == "Cabeza quieta tras el impacto")
    assert row["status"] in ("✔", "◐") and "stroke.head_still_after_cm" in row["ids"]
    assert "stroke.head_still_after_cm" in planned_keys() and "stroke.head_still_after_cm" in COACH
    d = tmp_path / "m1"
    d.mkdir()
    s = {"stroke": "forehand", "side": "near", "phases": {"impact": {"frame": 50}},
         "technique": {"classes": {}, "phases": {}, "stroke": {"head_still_after_cm": 3.1}}}
    (d / "strokes.json").write_text(json.dumps([s]), encoding="utf-8")
    item = next(i for i in audit([d], None)["items"] if i["name"].endswith("Cabeza quieta tras el impacto"))
    assert "stroke.head_still_after_cm" in item["keys"] and item["measured"] == 1.0
    s["technique"]["stroke"] = {}
    (d / "strokes.json").write_text(json.dumps([s]), encoding="utf-8")
    item = next(i for i in audit([d], None)["items"] if i["name"].endswith("Cabeza quieta tras el impacto"))
    assert item["status"] != "ok"                          # missing from the data: the audit says so


def _run(tmp_path, name, manifest, errors=None):
    d = tmp_path / name
    d.mkdir()
    s = {"stroke": "forehand", "side": "near", "phases": {"impact": {"frame": 50}}, "metrics": {}, "technique": {}}
    (d / "strokes.json").write_text(json.dumps([s]), encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    if errors is not None:
        (d / "strokes_errores.json").write_text(json.dumps(errors), encoding="utf-8")
    return d


def test_failed_strokes_camera_shots_and_time_can_fail(tmp_path):
    # 11-11 (review of the Base, R1): these three checks of the main tests of B1, B2 and B6 had never been seen failing
    bad = _run(tmp_path, "bad", {"probe": {"seconds": 1, "summary": {"duration_min": 10}},
                                 "views": {"seconds": 1000}, "fine": {"seconds": 3000}},
               errors=[{"t": 1.0, "error": "x"}, {"t": 2.0, "error": "y"}])
    by = {i["name"].split(":")[0]: i for i in audit([bad], None)["items"]}
    assert by["Golpes que fallaron al procesarse"]["status"] == "aviso" and "2 golpes" in by["Golpes que fallaron al procesarse"]["detail"]
    assert by["Tomas de cámara"]["status"] == "aviso"                   # 16.7 min > 15
    assert by["Tiempo"]["status"] == "aviso"                            # 67 min for 10 min of video: 23 h for 3.5 h
    good = _run(tmp_path, "good", {"probe": {"seconds": 1, "summary": {"duration_min": 60}},
                                   "views": {"seconds": 100}, "fine": {"seconds": 1800}}, errors=[])
    by = {i["name"].split(":")[0]: i for i in audit([good], None)["items"]}
    assert by["Golpes que fallaron al procesarse"]["status"] == "ok"
    assert by["Tomas de cámara"]["status"] == "ok" and by["Tiempo"]["status"] == "ok"


def test_an_impossible_base_width_is_not_shown_nor_counted(tmp_path):
    """28-11 (informe_6): one forehand of 426 had a base wider than 2.5 m (a foot misplaced by the homography). It is
    dropped when read, with the stance made from the same feet (read_limits; strokes.json stays as it is), and the
    audit says how many it hid instead of failing for a value nobody sees."""
    from tennisbio.read_limits import hide_impossible
    s = {"stance_width_m": 3.4, "stance": "abierto", "stance_angle_deg": 80.0, "court_pos_m": [1.0, 2.0]}
    assert hide_impossible(s) == ["stance_width_m"]
    assert s["stance_width_m"] is None and s["stance"] is None and s["stance_angle_deg"] is None
    assert s["court_pos_m"] == [1.0, 2.0]                                  # the position is another measure
    ok = {"stance_width_m": 0.9, "stance": "cerrado"}
    assert hide_impossible(ok) == [] and ok["stance"] == "cerrado"
    d = tmp_path / "m1"
    d.mkdir()
    rows = [{"stroke": "forehand", "side": "near", "stance_width_m": w, "stance": "abierto"} for w in (0.8, 3.1)]
    (d / "strokes.json").write_text(json.dumps(rows), encoding="utf-8")
    by = {i["name"]: i for i in audit([d], None)["items"]}
    it = by["Valores dentro de límites físicos"]
    assert it["status"] == "ok" and "quitados al leer, no se enseñan: stance_width_m 1" in it["detail"]
    assert json.loads((d / "strokes.json").read_text(encoding="utf-8"))[1]["stance_width_m"] == 3.1   # never rewritten


def test_each_measure_has_its_own_item_and_the_measure_requests_point_at_real_measures():
    """05-12 (M1-M4: «each measure reliable in the audit and not depending on the camera»): one item per judged measure,
    its verdict as the status («no comprobable» is not validated: a warning); the requests of those packages name only
    measures the report teaches, so a typo cannot leave a request without its check."""
    import re

    from tennisbio import audit
    from tennisbio.learn import content
    rel = {"loaded.x_factor": {"n": 40, "noise": 2.0, "spread": 9.0, "verdict": "fiable"},
           "class.finish": {"n": 40, "flip": 0.4, "verdict": "ruido"},
           "stroke.hip_rise": {"n": 3, "noise": 1.0, "spread": None, "verdict": "sin juzgar"},
           "impact.trunk_tilt": {"n": 40, "noise": 0.0, "spread": None, "verdict": "no comprobable"}}
    by = {i["name"]: i for i in audit.measure_items(rel)}
    assert by["Medida · loaded.x_factor · fiabilidad"]["status"] == "ok"
    assert "ruido 2.0 frente a 9.0" in by["Medida · loaded.x_factor · fiabilidad"]["detail"]
    assert by["Medida · class.finish · fiabilidad"]["status"] == "falta"
    assert "40 %" in by["Medida · class.finish · fiabilidad"]["detail"] or "40%" in by["Medida · class.finish · fiabilidad"]["detail"]
    assert by["Medida · stroke.hip_rise · fiabilidad"]["status"] == "pocos datos"
    assert by["Medida · impact.trunk_tilt · fiabilidad"]["status"] == "aviso"
    taught = {c["key"] for ph in content()["phases"] for c in ph["checkpoints"]}
    named = {k for n in (163, 164, 165, 166, 168, 180, 235, 169, 170, 171, 172, 173, 174, 175, 177, 178, 236, 167, 192,
                         179, 181, 190, 212)
             for k in re.findall(r"\^Medida · ([\w.\\]+) · ", audit.PETITIONS[n])}
    named = {k.replace("\\", "") for k in named}
    assert named and named <= taught | set(audit.JUDGED_TOO), named - taught
    rx = re.compile(audit.PETITIONS[166])
    assert rx.search("Medida · loaded.x_factor · cámara") and not rx.search("Medida · loaded.x_factor_b · cámara")


def test_the_report_marks_the_measures_the_camera_explains():
    """05-12 (M1-M4): a measure whose spread follows the camera (here the zoom, within each match) is marked «cámara»
    (never a target nor a difference); one that does not follow it keeps its verdict; noise stays noise."""
    import numpy as np

    from tennisbio.report import camera_gate
    rng = np.random.default_rng(1)
    rows = []
    for i in range(120):
        z = 1.0 + 0.3 * rng.standard_normal()
        H = [[100 * z, 0, 640], [0, -20 * z, 600 + 30 * rng.standard_normal()], [0, 0.02 * rng.random(), 1]]
        s = {"stroke": "forehand", "side": "near", "height_scale": {"px": 300 * z}, "camera_pitch_deg": 20 + rng.random(),
             "metrics": {}, "technique": {}}
        rows.append((i % 3, H, s))
    from tennisbio import audit
    vals = {id(s): {"loaded.hip_height": 50 + 20 * (H[0][0] / 100 - 1) + 0.5 * rng.standard_normal(),
                    "loaded.x_factor": 10 + 5 * rng.standard_normal()} for _, H, s in rows}
    orig = audit.stroke_values
    audit.stroke_values = lambda s: vals[id(s)]
    try:
        rel = {"loaded.hip_height": {"n": 120, "noise": 0.5, "spread": 6.0, "verdict": "fiable"},
               "loaded.x_factor": {"n": 120, "noise": 1.0, "spread": 5.0, "verdict": "fiable"},
               "stroke.wrist_drop": {"n": 120, "noise": 9.0, "spread": 1.0, "verdict": "ruido"}}
        marked = camera_gate(rel, rows, {"loaded.hip_height", "loaded.x_factor", "stroke.wrist_drop"})
    finally:
        audit.stroke_values = orig
    assert marked == ["loaded.hip_height"] and rel["loaded.hip_height"]["verdict"] == "cámara"
    assert rel["loaded.hip_height"]["camera"] >= 0.1
    assert rel["loaded.x_factor"]["verdict"] == "fiable" and rel["stroke.wrist_drop"]["verdict"] == "ruido"


def test_equivalent_strokes_judge_what_the_phase_instants_cannot():
    """05-12 (M1-M4): a measure «no comprobable» by moving the phases is judged on her equivalent strokes: one that
    follows the situation (equivalent strokes alike) is «fiable» by that test; one that changes at random between
    equivalent strokes stays «no comprobable»; other verdicts are untouched."""
    import numpy as np

    from tennisbio.report import pairs_check
    rng = np.random.default_rng(3)
    strokes = []
    for i in range(80):
        t = rng.uniform(0.6, 1.6)
        strokes.append({"side": "near", "sit": {"neutra": i < 5}, "tAvail": t, "m": {"contactH": 50.0}, "x": 0.0, "y": 0.0,
                        "lv": {"footwork.path_m": 2 + 4 * t + 0.05 * rng.standard_normal(),
                               "footwork.crossover_steps": float(rng.integers(0, 4)),
                               "loaded.x_factor": 10.0}})
    rel = {"footwork.path_m": {"n": 80, "noise": 0.0, "spread": None, "verdict": "no comprobable"},
           "footwork.crossover_steps": {"n": 80, "noise": 0.0, "spread": None, "verdict": "no comprobable"},
           "loaded.x_factor": {"n": 80, "noise": 1.0, "spread": 5.0, "verdict": "fiable"}}
    assert pairs_check(rel, strokes) == ["footwork.path_m"]
    assert rel["footwork.path_m"]["verdict"] == "fiable" and rel["footwork.path_m"]["method"] == "golpes equivalentes"
    assert rel["footwork.crossover_steps"]["verdict"] == "no comprobable" and "pairs_noise" in rel["footwork.crossover_steps"]
    assert "pairs_noise" not in rel["loaded.x_factor"]
    from tennisbio import audit
    item = audit.measure_items({"footwork.path_m": rel["footwork.path_m"]})[0]
    assert item["status"] == "ok" and "golpes equivalentes" in item["detail"]
    left = audit.measure_items({"footwork.crossover_steps": rel["footwork.crossover_steps"]})[0]
    assert left["status"] == "aviso" and "en golpes equivalentes cambia" in left["detail"]


def test_a_situation_with_few_strokes_passes_only_when_the_screen_says_so():
    """06-12 (M5): «cada situación con golpes suficientes o «pocos datos» dicho». A situation below min_n stays
    «pocos datos» unless the browser saw «Aprende» say so for every level of it."""
    from tennisbio.audit import scarce_said, situation_items

    strokes = [{"technique": {"classes": {"shot_angle": "angulado", "contact_type": "media volea"}}}] * 3
    items = situation_items(strokes, 12)
    by = {i["name"]: i for i in items}
    assert by["Golpe angulado (#132)"]["status"] == "pocos datos"
    scarce = {"shot_angle=angulado": {"n": 3, "few": True, "said": True, "min": 12},
              "contact_type=volea fuera de la línea de saque": {"n": 0, "few": True, "said": True, "min": 12},
              "contact_type=volea de fondo a media pista": {"n": 0, "few": True, "said": False, "min": 12},
              "net_ball=corta baja cerca de la red": {"n": 0, "few": True, "said": False, "min": 12}}
    scarce_said(items, scarce)
    assert by["Golpe angulado (#132)"]["status"] == "ok" and "3 golpes" in by["Golpe angulado (#132)"]["detail"]
    assert "la pantalla lo dice" in by["Golpe angulado (#132)"]["detail"]
    # every level must be said: one of the two volley levels is silent
    assert by["Volea fuera de la línea de saque"]["status"] == "pocos datos"
    assert "no dice que son pocos" in by["Bola corta baja cerca de la red (#157)"]["detail"]
    assert by["Bola corta alta cerca de la red (#158)"]["status"] == "pocos datos"     # not checked in the browser


def test_audio_court_distance_and_takeback_wording_items(tmp_path):
    """06-12 (M5, #131 #135 #215): each has its own item on the outputs."""
    from tennisbio.audit import audio_item, court_distance_item, takeback_bounce_item

    man = {"m": {"probe": {"summary": {"duration_min": 100}}, "audio": {"summary": {"onsets": 6000}}}}
    near = [{"impact_source": "ball+audio", "court_pos_m": [1.0, -1.0]}] * 3 + [{"impact_source": "ball"}]
    a = audio_item(near, man)
    assert a["status"] == "ok" and "60 impactos/min" in a["detail"] and "3 de sus 4" in a["detail"]
    assert audio_item(near, {"m": {"probe": {"summary": {"duration_min": 100}}}})["status"] == "falta"   # no sound pass
    assert audio_item([{"impact_source": "ball"}] * 4, man)["status"] == "falta"                      # sound confirms none
    (tmp_path / "index.html").write_text("A la red · m detrás de la línea de fondo", encoding="utf-8")
    c = court_distance_item(near, tmp_path)
    assert c["status"] == "ok" and "1.0 m detrás" in c["detail"] and "12.9 m de la red" in c["detail"]
    assert court_distance_item(near, None)["status"] == "falta"
    t = takeback_bounce_item()
    assert t["status"] == "ok", t["detail"]


def test_her_shot_outcome_is_judged_against_the_scoreboard():
    """06-12 (M7, #244): a shot not returned should win her the point, an error lose it (scoreboard's next change)."""
    from tennisbio.audit import point_outcome_item

    good = [{"outcome": "winner", "point_won": True}] * 18 + [{"outcome": "out", "point_won": False}] * 10 \
        + [{"outcome": "net", "point_won": True}] + [{"outcome": "rally", "point_won": True}] * 5
    it = point_outcome_item(good)
    assert it["status"] == "ok" and "28 de 29" in it["detail"] and "18 no devueltos" in it["detail"]
    bad = [{"outcome": "winner", "point_won": False}] * 15 + [{"outcome": "out", "point_won": False}] * 10
    assert point_outcome_item(bad)["status"] == "falta"
    assert point_outcome_item(good[:10])["status"] == "pocos datos"
    # 06-12: the disagreements are told by kind, with how many were her last shot seen in the point, and the outcomes
    # the rally check corrected (rally_links.rally_went_on) are counted
    mixed = good + [{"outcome": "out", "point_won": True, "shot_in_point": 3, "shots_in_point": 3}] * 2 \
        + [{"outcome": "rally", "outcome_ball": "out", "point_won": True}]
    det = point_outcome_item(mixed)["detail"]
    assert "desacuerdos: 2 «fuera» con el punto para ella, 1 «red» con el punto para ella" in det
    assert "(2 de 2 con número de golpe eran su último golpe visto del punto)" in det
    assert "1 resultados de la bola corregidos a «sigue»" in det


def test_lob_and_drop_shot_from_her_own_ball():
    """06-12 (#209, #210): a lob flies ≥ 2 s (apex ≈ g·t²/8 ≈ 4.9 m); a drop shot lands ≤ 3 m beyond the net, slow;
    nothing without the bounce or the flight time."""
    from tennisbio.situations import shot_kind

    assert shot_kind([1.0, 21.0], 2.1, 40) == "globo"
    assert shot_kind([2.0, 13.5], 0.9, 35) == "dejada"
    assert shot_kind([3.5, 14.0], 0.5, 90) == "otro"          # a fast short angle is not a drop shot
    assert shot_kind([0.0, 20.0], 1.1, 70) == "otro"
    assert shot_kind([2.0, 13.5], 0.9, None) == "otro"        # slow not known: not called a drop shot
    assert shot_kind(None, 1.0, 40) is None and shot_kind([1, 20], None, 40) is None


def test_the_users_example_with_no_exact_stroke_passes_only_if_the_screen_says_so(tmp_path):
    """06-12 (M5, #69): her five-condition example has no exact stroke in the six matches; that is honest only when
    «Aprende» says so (checked in the browser), never by inventing values."""
    from tennisbio.audit import _screens

    def item(ex):
        meta = {"screens": [], "learn": {"failures": [], "combinations": 1, "checkpoints_checked": 1,
                                         "with_exact_strokes": 0, "example": ex}}
        (tmp_path / "capturas.json").write_text(json.dumps(meta), encoding="utf-8")
        return next(i for i in _screens(tmp_path) if i["name"].startswith("Tu ejemplo"))

    base = {"exact": 0, "near": 1, "rows": 90, "valued": 48, "bad": [], "min": 12}
    said = item({**base, "few": True, "said": True})
    assert said["status"] == "ok" and "la pantalla lo dice" in said["detail"]
    assert item({**base, "few": True, "said": False})["status"] == "pocos datos"
    assert item({**base, "exact": 20, "few": False, "said": False})["status"] == "ok"
    assert item({**base, "bad": ["x"], "few": True, "said": True})["status"] == "falta"
    assert item({k: v for k, v in base.items() if k not in ("min",)})["status"] == "pocos datos"   # older captures


def test_where_her_ball_bounced_counts_as_shown_from_the_stroke_fields():
    """06-12 (#38): the bounce is on the stroke screen and in «Pista · Destino» (shotY, shotIn, m.shotDepth)."""
    from tennisbio.audit import shown_keys

    got = shown_keys({"strokes": [{"shotY": 20.1, "shotIn": True, "m": {"shotDepth": 3.7}}]})
    assert {"shot_bounce_m", "shot_in", "shot_depth_m"} <= got
    assert not {"shot_bounce_m", "shot_in", "shot_depth_m"} & shown_keys({"strokes": [{"shotY": None, "m": {}}]})


def test_the_first_step_type_gets_its_own_reliability_item():
    """06-12 (#171): the type of first step (feet panel of «Su derecha», not a checkpoint of «Aprende») is judged like a
    class: how often it flips when the phase instants move 1-2 frames; its request points at that item."""
    import re

    from tennisbio import audit
    from tennisbio.reliability import assess

    raw = [{"technique": {"footwork": {"first_step_type": "lateral" if i % 3 else "cruzado"},
                          "jitter": {"footwork.first_step_type": 0.0 if i % 5 else 0.25}}} for i in range(30)]
    rel = assess(raw, dict(audit.JUDGED_TOO))
    assert rel["footwork.first_step_type"]["verdict"] == "fiable" and rel["footwork.first_step_type"]["n"] == 30
    item = audit.measure_items(rel)[0]
    assert item["name"] == "Medida · footwork.first_step_type · fiabilidad" and item["status"] == "ok"
    assert re.search(audit.PETITIONS[171], item["name"])
