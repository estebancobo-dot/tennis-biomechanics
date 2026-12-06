import json

from tennisbio.audit import F3SET_KIND_ITEM, F3SET_RECALL_ITEM, f3set_detector_items

# the PC's recount of 11-11 (recall_validation_detector.json, summary): types right for 327 of 336 forehands and
# backhands and 129 of 130 serves
CONF = {"backhand->backhand": 147, "backhand->forehand": 2, "forehand->backhand": 5, "forehand->forehand": 180,
        "forehand->overhead": 2, "serve->backhand": 1, "serve->overhead": 129, "volley_other->backhand": 1}


def _write(tmp_path, summary):
    (tmp_path / "recall_validation_detector.json").write_text(json.dumps({"summary_valid": summary}), encoding="utf-8")
    return {i["name"]: i for i in f3set_detector_items(tmp_path)}


def test_the_detector_and_the_kinds_against_f3set_pass_with_the_pc_numbers(tmp_path):
    by = _write(tmp_path, {"total": {"recall": 0.90, "found": 466, "gt": 517}, "kind_confusion": CONF})
    assert by[F3SET_RECALL_ITEM]["status"] == "ok" and "466 de 517" in by[F3SET_RECALL_ITEM]["detail"]
    assert by[F3SET_KIND_ITEM]["status"] == "ok" and "327 de 336" in by[F3SET_KIND_ITEM]["detail"]


def test_few_strokes_found_or_kinds_mixed_up_fail(tmp_path):
    mixed = {**CONF, "forehand->backhand": 40}
    by = _write(tmp_path, {"total": {"recall": 0.70, "found": 362, "gt": 517}, "kind_confusion": mixed})
    assert by[F3SET_RECALL_ITEM]["status"] == "falta"
    assert by[F3SET_KIND_ITEM]["status"] == "falta" and "forehand→backhand 40" in by[F3SET_KIND_ITEM]["detail"]
    by = _write(tmp_path, {"total": {"recall": 0.9}})
    assert by[F3SET_KIND_ITEM]["status"] == "aviso"                     # no confusion measured: not a pass


def test_without_a_recount_nothing_passes(tmp_path):
    assert {i["status"] for i in f3set_detector_items(tmp_path / "nada")} == {"aviso"}


def test_each_annotated_technique_against_the_analysis_label(tmp_path):
    """06-12 (M6): per technique F3Set annotates, her strokes found and how many the analysis labels the same; the
    techniques it does not label are said («falta»), the rare ones are «pocos datos»; the cloud's tagged report counts."""
    from tennisbio.validation.recall_eval import technique_summary

    def row(shot, tech, step="encontrado", stroke="forehand", **cl):
        return {"shot": shot, "technique": tech, "step": step, "pred_stroke": stroke, "pred_classes": cl}

    attr = ([row("serve", "gs", stroke="overhead")] * 20 + [row("serve", "gs", step="no_candidato")] * 2
            + [row("stroke", "slice", swing="cortado (de arriba abajo)")] * 9 + [row("stroke", "slice", swing="plano")] * 3
            + [row("stroke", "gs", swing="cortado (de arriba abajo)")] * 2 + [row("stroke", "gs", swing="liftado (de abajo arriba)")] * 30
            + [row("return", "gs", play="resto")] * 12 + [row("stroke", "lob")] * 4 + [row("stroke", "volley", contact_type="volea")] * 3)
    bt = technique_summary(attr)
    assert bt["serve"]["gt"] == 22 and bt["serve"]["found"] == 20 and bt["serve"]["agree"] == 20
    assert bt["slice"]["agree"] == 9 and bt["slice"]["false_labels"] == 2 and bt["slice"]["precision"] == round(9 / 11, 3)
    assert bt["lob"]["labels"] is True and bt["lob"]["agree"] == 0 and bt["drop"]["gt"] == 0
    # the false labels and the missed ones say where they come from (f3set_m6: «cortado» at 22 % precision)
    assert bt["slice"]["false_from"] == [["stroke/gs", 2]] and bt["slice"]["missed_as"] == [["forehand: swing plano", 3]]
    assert bt["slice"]["false_said"] == [["forehand: swing cortado (de arriba abajo)", 2]]
    # a serve is an overhead too: never a smash (f3set_m6 counted her 131 serves as smashes)
    assert bt["smash"]["false_labels"] == 0
    smash = technique_summary([{**row("stroke", "smash", stroke="overhead"), "pred_shot_in_point": 4}])["smash"]
    assert smash["agree"] == 1
    reports = tmp_path / "datasets" / "reports"
    reports.mkdir(parents=True)
    (reports / "recall_validation_detector_m6.json").write_text(json.dumps({"summary_valid": {
        "total": {"recall": 0.9, "found": 466, "gt": 517}, "kind_confusion": CONF, "by_technique": bt}}), encoding="utf-8")
    by = {i["name"]: i for i in f3set_detector_items(tmp_path / "output")}
    assert by[F3SET_RECALL_ITEM]["status"] == "ok" and "recall_validation_detector_m6.json" in by[F3SET_RECALL_ITEM]["detail"]
    assert by["Tipo de golpe frente a F3Set: saque"]["status"] == "ok"
    assert by["Tipo de golpe frente a F3Set: cortado"]["status"] == "ok"            # 9 of 12 (75 %), precision 82 %
    assert "las etiquetas falsas eran (F3Set): stroke/gs 2" in by["Tipo de golpe frente a F3Set: cortado"]["detail"]
    assert by["Tipo de golpe frente a F3Set: resto"]["status"] == "ok"
    assert by["Tipo de golpe frente a F3Set: volea"]["status"] == "pocos datos"
    assert by["Tipo de golpe frente a F3Set: globo"]["status"] == "pocos datos"      # 4 annotated: too few to judge


def test_rally_length_and_outcome_against_f3set(tmp_path):
    """06-12 (M7, #185 #187): her shots in the point and her shot's outcome (winner / error, forced or not) against
    F3Set, which annotates every shot of the point and its outcome; only where the analysis decides them."""
    from tennisbio.validation.recall_eval import outcome_summary, player_points, rally_summary

    clip = {"video": "m_100_400", "fps": 25, "near_name": "Elena Rybakina", "far_name": "X",
            "events": [{"frame": 10, "label": "near_deuce_serve_fh_gs_T_-_in"},
                       {"frame": 40, "label": "far_ad_return_bh_gs_CC_-_in"},
                       {"frame": 70, "label": "near_deuce_stroke_fh_gs_DL_approach_in"},
                       {"frame": 99, "label": "far_ad_stroke_fh_gs_CC_-_in"},
                       {"frame": 130, "label": "near_deuce_stroke_fh_volley_CC_-_winner"}]}
    p, = player_points([clip], "Rybakina")
    mine = [e for e in p["events"] if e["who"] == "target"]
    assert [(e["her_k"], e["her_n"]) for e in mine] == [(1, 3), (2, 3), (3, 3)]
    assert mine[1]["approach"] is True and mine[2]["outcome"] == "winner"

    def row(n, k, gt, ours, intent=None, step="encontrado"):
        return {"step": step, "her_n": n, "her_k": k, "outcome": gt, "pred_outcome": ours, "pred_intent": intent,
                "pred_shots_in_point": n if ours != "rally" else n + 1, "pred_shot_in_point": k}
    attr = ([row(3, 1, "in", "rally")] * 10 + [row(4, 4, "winner", "winner")] * 8 + [row(2, 2, "unforced-err", "out", "neutra")] * 8
            + [row(5, 5, "forced-err", "net", "defensa")] * 4 + [row(3, 3, "winner", None)] * 5 + [row(2, 1, "in", "out")] * 2)
    ry, oc = rally_summary(attr), outcome_summary(attr)
    assert ry["counted"] == 37 and ry["length_within_1"] == 1.0
    assert oc["annotated"] == 37 and oc["known"] == 32 and oc["agreement"] == round(30 / 32, 3)
    assert oc["by_class"]["error"]["precision"] == round(12 / 14, 3) and oc["forced"]["agreement"] == 1.0
    reports = tmp_path / "datasets" / "reports"
    reports.mkdir(parents=True)
    (reports / "recall_validation_detector_m7.json").write_text(json.dumps({"summary_valid": {
        "total": {"recall": 0.9, "found": 466, "gt": 517}, "kind_confusion": CONF, "rally": ry, "outcome": oc}}),
        encoding="utf-8")
    by = {i["name"]: i for i in f3set_detector_items(tmp_path / "output")}
    assert by["Longitud del peloteo frente a F3Set (#185)"]["status"] == "ok"
    assert by["Ganador / error frente a F3Set (#187)"]["status"] == "ok"
    assert by["Error forzado o no frente a F3Set (#187)"]["status"] == "ok"          # 12 errors, all right
    oc["forced"].update(agree=5, agreement=round(5 / 12, 3))
    (reports / "recall_validation_detector_m7.json").write_text(json.dumps({"summary_valid": {
        "total": {"recall": 0.9, "found": 466, "gt": 517}, "kind_confusion": CONF, "rally": ry, "outcome": oc}}),
        encoding="utf-8")
    fo = {i["name"]: i for i in f3set_detector_items(tmp_path / "output")}["Error forzado o no frente a F3Set (#187)"]
    assert fo["status"] == "aviso" and "no medible desde la tele" in fo["detail"]


def test_the_techniques_are_recomputed_from_the_saved_rows(tmp_path):
    """06-12: f3set_m6 counted her 131 serves as smashes; the audit reads the per-technique comparison again from the
    saved rows (same matches as the summary), so the fix reaches it without another F3Set run on the GPU. A technique
    the rows do not annotate (the approach, before 06-12) keeps the summary's own."""
    rows = ([{"match": "a", "shot": "serve", "technique": "gs", "step": "encontrado", "pred_stroke": "overhead",
              "pred_classes": {}}] * 12
            + [{"match": "bad", "shot": "stroke", "technique": "volley", "step": "encontrado", "pred_stroke": "forehand",
                "pred_classes": {"contact_type": "volea"}}] * 5)
    old_bt = {"smash": {"name": "remate", "gt": 0, "found": 0, "labels": True, "agree": 0, "false_labels": 12},
              "approach": {"name": "subida a la red", "gt": 30, "found": 25, "labels": True, "agree": 20, "agreement": 0.8,
                           "false_labels": 2, "precision": 0.91}}
    reports = tmp_path / "datasets" / "reports"
    reports.mkdir(parents=True)
    (reports / "recall_validation_detector_m6.json").write_text(json.dumps({
        "summary_valid": {"total": {"recall": 0.9, "found": 466, "gt": 517}, "kind_confusion": CONF, "by_technique": old_bt},
        "excluded": ["bad"], "strokes": rows}), encoding="utf-8")
    by = {i["name"]: i for i in f3set_detector_items(tmp_path / "output")}
    assert "otros 0 golpes con esa etiqueta" in by["Tipo de golpe frente a F3Set: remate"]["detail"]
    assert "0 de 0 anotados" in by["Tipo de golpe frente a F3Set: volea"]["detail"]          # the excluded match is out
    assert "25 de 30 anotados" in by["Tipo de golpe frente a F3Set: subida a la red"]["detail"]


def test_a_serve_is_never_a_slice_or_a_volley_in_the_saved_rows(tmp_path):
    """informe_16: 17 of the 22 false slices and 17 of the 21 false volleys were her serves («overhead: swing cortado»,
    «contact_type volea fuera de la línea de saque»). The comparison reads the labels as the report shows them, also
    from the rows saved before 06-12; the approach's measure says where the annotated ones fall."""
    from tennisbio.audit import technique_items
    from tennisbio.validation.recall_eval import technique_summary

    def row(shot, tech, stroke, dy=None, approach=None, **cl):
        return {"shot": shot, "technique": tech, "step": "encontrado", "pred_stroke": stroke, "pred_classes": cl,
                "pred_recovery_dy_m": dy, "approach": approach}

    attr = ([row("serve", "-", "overhead", swing="cortado (de arriba abajo)", contact_type="volea fuera de la línea de saque")] * 17
            + [row("stroke", "slice", "backhand", swing="cortado (de arriba abajo)")] * 6
            + [row("stroke", "gs", "forehand", dy=v) for v in (0.1, 0.3, 0.5, 0.8)]
            + [row("stroke", "gs", "forehand", dy=v, approach=True) for v in (1.1, 2.0)])
    bt = technique_summary(attr)
    assert bt["slice"]["false_labels"] == 0 and bt["slice"]["precision"] == 1.0
    assert bt["volley"]["false_labels"] == 0
    assert bt["approach"]["measure"] == {"key": "recovery_dy_m", "annotated": [1.1, 2.0], "others": [0.25, 0.4, 0.57]}
    it = {i["name"]: i for i in technique_items({"by_technique": bt})}["Tipo de golpe frente a F3Set: subida a la red"]
    assert "recovery_dy_m en las anotadas: 1.1, 2" in it["detail"] and "0.25 / 0.4 / 0.57" in it["detail"]


def test_the_outcomes_missed_say_what_was_read_and_why(tmp_path):
    """M7 (informe_16: winner recall 2 %, error 53 %): of each annotated winner or error we missed, what the analysis said
    and which reading decided it (outcome.BY), in the summary and in the audit."""
    from tennisbio.audit import point_items
    from tennisbio.validation.recall_eval import outcome_summary

    def row(gt, ours, by):
        return {"step": "encontrado", "outcome": gt, "pred_outcome": ours, "pred_outcome_by": by, "her_n": 2, "her_k": 2}
    attr = ([row("winner", "rally", "sound")] * 6 + [row("winner", "rally", "opp_hit")] * 2 + [row("winner", None, None)] * 3
            + [row("unforced-err", "rally", "sound")] * 4 + [row("in", "rally", "sound")] * 30)
    oc = outcome_summary(attr)
    assert oc["missed"]["winner"] == [["in (sound)", 6], ["sin decidir (—)", 3], ["in (opp_hit)", 2]]
    assert oc["missed"]["error"] == [["in (sound)", 4]]
    it = {i["name"]: i for i in point_items({"outcome": oc})}["Ganador / error frente a F3Set (#187)"]
    assert "de los winner no reconocidos dijo: in (sound) 6" in it["detail"]


def test_the_invented_strokes_breakdown_is_in_the_audit(tmp_path):
    reports = tmp_path / "datasets" / "reports"
    reports.mkdir(parents=True)
    (reports / "recall_validation_detector_m8.json").write_text(json.dumps({"summary_valid": {
        "total": {"recall": 0.9, "found": 466, "gt": 517}, "kind_confusion": CONF,
        "precision": {"predicted_in_points": 500, "true": 466, "opponent_strokes": 9, "other": 25, "precision": 0.932},
        "false_kinds": {"opponent": 9, "hers_off_instant": 15, "no_hit_near": 10, "by_source": {"ball+pose": 20}}}}),
        encoding="utf-8")
    from tennisbio.audit import f3set_precision_item
    it = f3set_precision_item(tmp_path / "output")
    assert "15 a menos de 0,5 s de un golpe suyo" in it["detail"] and "hallados por: ball+pose 20" in it["detail"]
