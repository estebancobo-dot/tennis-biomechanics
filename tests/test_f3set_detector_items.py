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
    reports = tmp_path / "datasets" / "reports"
    reports.mkdir(parents=True)
    (reports / "recall_validation_detector_m6.json").write_text(json.dumps({"summary_valid": {
        "total": {"recall": 0.9, "found": 466, "gt": 517}, "kind_confusion": CONF, "by_technique": bt}}), encoding="utf-8")
    by = {i["name"]: i for i in f3set_detector_items(tmp_path / "output")}
    assert by[F3SET_RECALL_ITEM]["status"] == "ok" and "recall_validation_detector_m6.json" in by[F3SET_RECALL_ITEM]["detail"]
    assert by["Tipo de golpe frente a F3Set: saque"]["status"] == "ok"
    assert by["Tipo de golpe frente a F3Set: cortado"]["status"] == "ok"            # 9 of 12 (75 %), precision 82 %
    assert by["Tipo de golpe frente a F3Set: resto"]["status"] == "ok"
    assert by["Tipo de golpe frente a F3Set: volea"]["status"] == "pocos datos"
    assert by["Tipo de golpe frente a F3Set: globo"]["status"] == "pocos datos"      # 4 annotated: too few to judge
