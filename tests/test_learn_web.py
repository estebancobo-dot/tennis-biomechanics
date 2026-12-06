"""«Aprende su derecha» checked in a real browser over every combination of conditions, on a large
synthetic set that covers every level (the PC tests never have enough strokes to fill them)."""
import json
import random
from pathlib import Path

import pytest

from tennisbio.catalog import Match, Player
from tennisbio.learn import CONDITIONS, learn_keys
from tennisbio.report import build

CHROMIUM = Path("/opt/pw-browsers/chromium")


def synthetic(n=400, seed=3, timing=False):
    """timing: also her stroke's moments, the opponent's hit and the kinetic chain, as every real stroke has them
    (14-11: without them «Su ritmo y su cadena cinética» never showed in the tests, and on the real report it pushed
    the lesson video below the first screen)."""
    rnd = random.Random(seed)
    rnd_t = random.Random(seed + 2000)
    # the conditions draw from their own generator: adding a condition (20-10: golpe angulado, bola corta
    # cerca de la red) must not reshuffle the measures of every stroke
    rnd_c = random.Random(seed + 1000)
    out = []
    for i in range(n):
        tech = {"phases": {}, "stroke": {}, "classes": {}, "footwork": {}}
        for k in learn_keys():
            if k.startswith("practice."):
                continue
            grp, name = k.split(".", 1)
            if grp == "class":
                continue
            v = rnd.choice([True, False]) if name in ("step_in", "braking_step", "drag_foot", "rear_leg_step_after", "back_heel_lift") else round(rnd.uniform(-1, 1) * 40, 2)
            if rnd.random() < 0.15:                 # missing values happen: the screen must say why
                continue
            if grp in ("stroke", "footwork"):
                tech[grp][name] = v
            else:
                tech["phases"].setdefault(grp, {})[name] = v
        for d, (_, levels) in CONDITIONS.items():
            tech["classes"][d] = rnd_c.choice(list(levels))
        for c in ("ready_hands", "takeback", "stance_loaded", "ball_phase", "finish", "recovery_first_step", "approach_main"):
            tech["classes"][c] = rnd.choice(["a", "b", "c"])
        tech["footwork"]["steps_reliable"] = rnd.random() > 0.4
        # one measure that jumps between neighbouring frames far more than between strokes: noise
        tech["jitter"] = {"loaded.face_tilt": 200.0, "loaded.shoulder_turn": 0.5, "class.takeback": 0.75}
        out.append({"stroke": "forehand", "match_time_s": 10.0 + i, "impact_source": "audio+ball+swing", "review": [],
                    "metrics": {"contact_height_pct": 55.0}, "phases": {"impact": {"t_rel": 0.0}, "ready": {"t_rel": -0.6}},
                    "technique": tech, "court_pos_m": [1.0, -1.0], "stance": tech["classes"]["stance_impact"]})
        if timing:
            j = lambda: rnd_t.uniform(-0.05, 0.05)
            out[-1]["metrics"]["time_available_s"] = round(1.3 + j(), 3)
            out[-1]["phases"] = {"ready": {"t_rel": round(-0.9 + j(), 3), "method": "split_step_landing"},
                                 "takeback": {"t_rel": round(-0.7 + j(), 3)}, "loaded": {"t_rel": round(-0.3 + j(), 3)},
                                 "acceleration": {"t_rel": round(-0.12 + j() / 5, 3)}, "impact": {"t_rel": 0.0},
                                 "finish": {"t_rel": round(0.3 + j(), 3)}, "recovery": {"t_rel": round(0.6 + j(), 3)}}
            out[-1]["chain"] = {"version": 2, "proximal_to_distal": True,
                                "peaks_s": {"pelvis": round(-0.1 + j() / 5, 3), "trunk": round(-0.06 + j() / 5, 3),
                                            "arm": round(-0.02 + j() / 5, 3)}}
    return out


PARTS = 4      # 11-11: the >600 combinations in 4 shares that run at once (pytest -n); together, every one once


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
@pytest.mark.parametrize("part", range(PARTS))
def test_every_combination_of_learn_screen(tmp_path, part):
    from playwright.sync_api import sync_playwright

    from tennisbio.learn_check import check_page

    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(synthetic()), encoding="utf-8")
    (d / "probe.json").write_text(json.dumps({"duration": 3600}))
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        r = check_page(pg, part=part, parts=PARTS)
        b.close()
    assert not errors, errors[:3]
    assert r["combinations"] > 600 // PARTS and r["with_exact_strokes"] > 400 // PARTS
    assert not r["failures"], r["failures"][:5]
    if part == 0:
        assert r["example"]["rows"] > 40 and r["rows_all"] >= r["valued_all"] > 0


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
def test_the_learn_check_expects_no_target_on_a_measure_the_camera_explains(tmp_path):
    """05-12 (informe_9): the report drops «Tu objetivo» on a measure marked «depende de la cámara»; the check of every
    combination must expect that, and fail if a target came back."""
    from playwright.sync_api import sync_playwright

    from tennisbio.learn_check import check_page

    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(synthetic()), encoding="utf-8")
    (d / "probe.json").write_text(json.dumps({"duration": 3600}))
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page()
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        key = pg.evaluate("Object.keys(LEARN.targets).find(k => document.querySelector(`.cpk[data-key='${k}'] .mine`))")
        pg.evaluate(f"DATA.reliability['{key}'] = {{verdict: 'cámara', camera: 0.5, chance: 0.03, n: 40}}; renderLearn()")
        r = check_page(pg, part=0, parts=PARTS)
        b.close()
    assert key and not r["failures"], r["failures"][:5]


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
def test_a_situation_with_few_strokes_says_so_and_the_check_sees_it(tmp_path):
    """06-12 (M5): a condition with fewer strokes than the lesson needs says «valores provisionales» or «ninguno
    exacto» on screen; the check records it per condition, and fails when the screen keeps quiet."""
    from playwright.sync_api import sync_playwright

    from tennisbio.learn_check import check_page

    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(synthetic(n=40)), encoding="utf-8")   # few strokes per level
    (d / "probe.json").write_text(json.dumps({"duration": 3600}))
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    quiet = ("const _r = renderLearn; renderLearn = function () { _r(); const e = document.getElementById('a-res'); "
             "e.innerHTML = e.innerHTML.replace(/valores provisionales: menos de \\d+ golpes|Ninguno exacto todavía|"
             "Ninguno de sus golpes cumple/g, ''); }")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page()
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        said = check_page(pg, part=0, parts=PARTS)
        pg.evaluate(quiet)
        hidden = check_page(pg, part=0, parts=PARTS)
        b.close()
    few = {k: v for k, v in said["scarce"].items() if v["few"]}
    assert few and all(v["said"] for v in few.values()), few
    assert any(v["n"] > 0 for v in few.values()), few
    assert not any("sin decir que son pocos" in b for f in said["failures"] for b in f["bad"]), said["failures"][:3]
    assert any("sin decir que son pocos" in b for f in hidden["failures"] for b in f["bad"]), hidden["failures"][:3]
    assert not any(v["said"] for v in hidden["scarce"].values())


def test_the_parts_cover_every_combination_once():
    from tennisbio.learn import content
    from tennisbio.learn_check import USER_EXAMPLE, combos
    want = {d: list(v["levels"]) for d, v in content()["conditions"].items()}
    todo = combos(want, None, True)
    special = [x for x in todo if not x or x == USER_EXAMPLE]
    rest = [x for x in todo if x and x != USER_EXAMPLE]
    shares = [(special if k == 0 else []) + rest[k::PARTS] for k in range(PARTS)]
    assert sum(len(x) for x in shares) == len(todo)


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
def test_noise_is_not_shown_as_her_value(tmp_path):
    from playwright.sync_api import sync_playwright

    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(synthetic(60)), encoding="utf-8")
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page()
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.evaluate("document.querySelector('.nav button[data-tab=\"aprende\"]').click()")
        pg.evaluate("document.getElementById('a-more').open = true; document.getElementById('a-phases-d').open = true")   # the extras, unfolded
        txt = lambda k: pg.evaluate(f"document.querySelector('.cpk[data-key=\"{k}\"]').children[1].innerText")
        noisy, good, flip = txt("loaded.face_tilt"), txt("loaded.shoulder_turn"), txt("class.takeback")
        b.close()
    assert "no fiable desde la tele" in noisy and "golpes" not in noisy.split("no fiable")[0]
    assert "no fiable" not in good and "°" in good
    assert "no fiable desde la tele" in flip and "%" in flip


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
def test_signature_shows_what_she_repeats(tmp_path):
    from playwright.sync_api import sync_playwright

    rows = synthetic(40)
    for i, r in enumerate(rows):                 # she always loops the takeback; the finish varies
        r["technique"]["classes"]["takeback"] = "bucle"
        r["technique"]["jitter"] = {}
        r["video"] = None
    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(rows), encoding="utf-8")
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page()
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.evaluate("document.querySelector('.nav button[data-tab=\"aprende\"]').click()")
        pg.evaluate("document.getElementById('a-more').open = true")          # «Su firma» lives in the extras
        sig = pg.evaluate("document.getElementById('a-sig').innerText")
        b.close()
    assert "Estilo de su derecha: preparación bucle (100 %)" in sig
    assert "bucle en 40 de 40 golpes" in sig and "Cópialo:" in sig


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
def test_target_with_her_number_guide_and_glossary(tmp_path):
    from playwright.sync_api import sync_playwright

    rows = synthetic(40)
    for r in rows:                                # she drops 14 cm; the face tilt is noise (jitter 200)
        r["technique"]["stroke"]["hip_drop_cm"] = 14.0
        r["technique"]["jitter"]["stroke.hip_drop_cm"] = 0.5
    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(rows), encoding="utf-8")
    html = build([Match("m1", None, Player("p", "P", height_m=1.84))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.evaluate("document.querySelector('.nav button[data-tab=\"aprende\"]').click()")
        mine = lambda k: pg.evaluate(f"(document.querySelector('.cpk[data-key=\"{k}\"] .mine') || {{}}).textContent || ''")
        before, noisy = mine("stroke.hip_drop_cm"), mine("loaded.face_tilt")
        pg.fill("#a-uh", "1.70")
        pg.dispatch_event("#a-uh", "change")
        after = mine("stroke.hip_drop_cm")
        # 05-12: a measure the camera explains keeps its value with the warning, never a target
        pg.evaluate("DATA.reliability['stroke.hip_drop_cm'] = {verdict: 'cámara', camera: 0.5, chance: 0.03, n: 40}; renderLearn()")
        camera = mine("stroke.hip_drop_cm")
        badge = pg.evaluate("(document.querySelector('.cpk[data-key=\"stroke.hip_drop_cm\"]') || {}).textContent || ''")
        guide = pg.evaluate("document.getElementById('a-guide').hidden")
        pg.evaluate("document.getElementById('a-more').open = true")          # the guide lives in the extras
        pg.click("#a-guide-x")
        hidden = pg.evaluate("[document.getElementById('a-guide').hidden, document.getElementById('a-guide-show').hidden]")
        terms = pg.evaluate("[document.querySelectorAll('#a-gloss dt').length, document.querySelectorAll('#a-phases abbr.gl').length]")
        b.close()
    assert not errors, errors[:3]
    assert "Baja la cadera unos 14 cm desde la espera" in before and "como ella" in before
    assert noisy == ""                            # noise never becomes a target
    assert "unos 13 cm (a tu altura)" in after    # 14 × 1.70 / 1.84
    assert camera == "" and "depende de la cámara" in badge
    assert guide is False and hidden == [True, False]
    assert terms[0] >= 20 and terms[1] > 0


def _first_sentence(t: str) -> str:
    """lShort of the report: the first sentence (up to «.» or «:») when it says something, never inside a parenthesis."""
    import re
    for m in re.finditer(r"[.:](?=\s|$)", t):
        h = t[:m.end()]
        if h.count("(") == h.count(")"):
            return h[:-1] + "." if len(h) > 25 else t
    return t


def test_every_lesson_key_has_a_one_line_cue():
    """R39 (14-11): «una línea de Cómo» (design §1.5): every key the lesson can show has a cue of at most 12 words (its
    own short cue or the first sentence of the whole one, which stays in «Más»); the fixed text of any 3 keys of a phase
    leaves room for her values (the audit allows 120 words of keys; on the real report the armado had 124)."""
    from tennisbio.learn import LESSON_CUE, LESSON_CUE_MAX_WORDS, content

    c = content()
    by = {p["key"]: p for ph in c["phases"] for p in ph["checkpoints"]}
    assert set(LESSON_CUE) <= set(by) and c["lesson_cue"] == LESSON_CUE
    assert _first_sentence("Prepara como ella (arriba: compacta o amplia) y sin pararte: la raqueta no se queda.") \
        == "Prepara como ella (arriba: compacta o amplia) y sin pararte."
    for ph, lesson in c["lesson"].items():
        fixed = []
        for k in lesson["keys"]:
            if k not in by:
                continue
            cue = LESSON_CUE.get(k) or _first_sentence(by[k]["cue"])
            assert len(cue.split()) <= LESSON_CUE_MAX_WORDS, (k, cue)
            unit = "" if k.startswith("class.") else by[k]["read"].split(" (")[0]
            fixed.append(len(" ".join(["1", by[k]["label"], unit, "Cómo:", cue]).split()))
        assert sum(sorted(fixed, reverse=True)[:3]) <= 90, (ph, fixed)


def test_guide_keys_are_checkpoints_with_targets():
    """The keys of a forehand guide that we already measured are taught in «Cópiala», each with her
    number as a target (turn before the net, hand and elbow at the loaded position, contact against the
    top of the bounce, high finish) and the backswing form. «No pause at the top» is not: the still hand
    does not say whether the racket stops (docs/validacion.md); it is told as not measurable from TV."""
    from tennisbio.explain import NOT_MEASURABLE
    from tennisbio.learn import LESSON, NOT_FROM_TV, SYMPTOMS
    from tennisbio.explain import CLASS_PHASE
    from tennisbio.learn import TARGETS, learn_keys

    keys = set(learn_keys())
    for k in ("stroke.takeback_vs_net", "stroke.dur_preparation", "loaded.wrist_dom_vs_shoulder", "loaded.elbow_dom",
              "stroke.contact_vs_top", "finish.wrist_dom_vs_shoulder"):
        assert k in keys and k in TARGETS, k
    k = "stroke.pause_at_loaded"
    assert k not in keys and k not in TARGETS and all(k not in ks for _, ks in LESSON.values())
    assert all(k not in ks for _, _, ks in SYMPTOMS)
    assert any(w.startswith("Pausa arriba") and "no medible desde la tele" in h.lower() for w, h in NOT_FROM_TV)
    assert any(t.startswith("Pausa arriba") for t in NOT_MEASURABLE)
    assert "class.takeback_loop" in keys and CLASS_PHASE["takeback_loop"] == "loaded"


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
def test_lesson_meets_the_requirements(tmp_path):
    """«La lección», checked as the user's requirements say: every phase with at most 3 keys, each with
    her value, a drill and how to check it; one screen and a half at most; no sideways scroll on a phone;
    the full list of measures still there (folded); no page errors."""
    from playwright.sync_api import sync_playwright

    from tennisbio.learn_check import check_lesson

    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(synthetic(200, timing=True)), encoding="utf-8")
    (d / "probe.json").write_text(json.dumps({"duration": 3600}))
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        r = check_lesson(pg)
        n_cards = pg.evaluate("document.querySelectorAll('#a-phases .cpk').length")
        pg.set_viewport_size({"width": 390, "height": 844})
        pg.wait_for_timeout(300)
        wide = pg.evaluate("document.documentElement.scrollWidth")
        b.close()
    assert not errors, errors[:3]
    assert len(r["phases"]) == 9 and not r["failures"], r["failures"]
    assert r["with_keys"] == 9 and all(1 <= x["keys"] <= 3 for x in r["phases"])
    assert n_cards == len([k for k in learn_keys()])          # nothing removed: every measure still listed
    assert wide <= 400


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
@pytest.mark.parametrize("w,h", [(1280, 900), (1440, 900), (390, 844)])
def test_entry_and_every_screen_meet_the_design(tmp_path, w, h):
    """docs/diseno_definitivo.md §5: the lesson video in the first screen, few headings and buttons
    when it opens, no sideways scroll on any screen, no file name as the title of a stroke."""
    from playwright.sync_api import sync_playwright

    from tennisbio.learn_check import check_entry

    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(synthetic(120, timing=True)), encoding="utf-8")
    (d / "probe.json").write_text(json.dumps({"duration": 3600}))
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": w, "height": h})
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(600)
        r = check_entry(pg)
        b.close()
    assert not errors, errors[:3]
    assert not r["failures"], r["failures"]
    assert r["entry"]["vid_top"] < (0.55 * h if w < 600 else h)


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
def test_report_with_no_strokes_opens_without_errors(tmp_path):
    from playwright.sync_api import sync_playwright

    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text("[]", encoding="utf-8")
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        note = pg.evaluate("(document.getElementById('empty-note') || {}).innerText || ''")
        b.close()
    assert not errors, errors[:3]
    assert "Todavía no hay golpes analizados" in note


def test_symptoms_link_late_signs_and_errors():
    """Olivari (docs/investigacion_youtube_usuario.md, propuestas 1-2): «Llegas tarde» and «La bola se va
    larga» compare with hitting while moving back and with the ball falling; «La bola se va a la red» says
    where her errors go."""
    from tennisbio.learn import content

    sy = {s["s"]: s for s in content()["symptoms"]}
    for t in ("Llegas tarde: golpeas con la bola a tu lado", "La bola se va larga"):
        assert {"class.back_at_impact", "class.ball_phase", "stroke.contact_vs_top"} <= set(sy[t]["keys"])
        assert [k for k, _, _ in sy[t]["shares"]] == ["class.back_at_impact", "class.ball_phase"]
    assert sy["La bola se va a la red"]["errors"] is True and content()["errors_min"] >= 5
    keys = set(learn_keys())
    assert all(k in keys for s in sy.values() for k in s["keys"])          # every chip has its card


def _symptom_rows(n_err):
    rows = synthetic(40)
    for i, r in enumerate(rows):
        r["technique"]["classes"]["back_at_impact"] = i % 4 == 0              # 10 of 40 moving back
        r["technique"]["classes"]["ball_phase"] = "bola cayendo" if i % 5 == 0 else "bola subiendo"   # 8 of 40
        r["technique"]["jitter"] = {}
        r.pop("outcome", None)
        if i < n_err:                         # errors: half to the net, then long and wide from the bounce
            if i % 2 == 0:
                r["outcome"] = "net"
            else:
                r["outcome"], r["shot_in"] = "out", False
                r["shot_bounce_m"] = [1.0, 25.0] if i % 4 == 1 else [5.0, 20.0]
        elif i < 30:
            r["outcome"] = "rally"
    return rows


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
@pytest.mark.parametrize("n_err", [8, 3])
def test_symptoms_show_her_late_signs_and_errors(tmp_path, n_err):
    from playwright.sync_api import sync_playwright

    d = tmp_path / "m1"
    d.mkdir()
    (d / "strokes.json").write_text(json.dumps(_symptom_rows(n_err)), encoding="utf-8")
    html = build([Match("m1", None, Player("p", "P"))], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page()
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.evaluate("document.querySelector('.nav button[data-tab=\"aprende\"]').click()")
        pg.evaluate("['a-more', 'a-phases-d'].forEach(id => { const d = document.getElementById(id); if (d) d.open = true; })")
        items = pg.evaluate("[...document.querySelectorAll('#a-sym li')].map(li => li.innerText)")
        b.close()
    assert not errors, errors[:3]
    late = next(t for t in items if t.startswith("Llegas tarde"))
    long_ = next(t for t in items if t.startswith("La bola se va larga"))
    net = next(t for t in items if t.startswith("La bola se va a la red"))
    for t in (late, long_):
        assert "Ella, golpea retrocediendo: 25 % de sus golpes (10 de 40)" in t
        assert "Ella, toma la bola cayendo: 20 % de sus golpes (8 de 40)" in t
        assert "Golpea retrocediendo" in t and "Bola subiendo, arriba o cayendo" in t
    assert "Ella, golpea retrocediendo" not in net
    if n_err >= 5:     # 8 errors: 4 net, 2 long (y > 23.77), 2 wide (|x| > 4.115)
        assert "Sus errores (probable" in net
        assert "4 a la red (50 %)" in net and "2 largos (25 %)" in net and "2 anchos (25 %)" in net
        assert "de 8 errores; resultado conocido en 30 de 40 golpes" in net
    else:
        assert "pocos datos: solo 3 errores" in net and "a la red (" not in net


def test_the_free_arm_at_the_acceleration_and_the_impact_is_taught():
    """#193 (guía Ivanovic, hueco 10): the free arm folds at the acceleration and does not cross at the impact. Both are
    measured per phase (technique), taught as checkpoints with her value, a check pointing at it, why it matters and a
    short cue; the sideways measures speak of sides, never of a height («por encima de la cadera» was wrong)."""
    import re

    from tennisbio.audit import PETITIONS
    from tennisbio.explain import COACH
    from tennisbio.learn import CHECKS, LESSON, LESSON_CUE, TARGETS, content

    by = {p["key"]: p for ph in content()["phases"] for p in ph["checkpoints"]}
    for k in ("acceleration.elbow_non", "impact.wrist_non_lateral"):
        assert k in by and k in TARGETS and k in CHECKS and k in COACH and k in LESSON_CUE, k
        assert k in LESSON[k.split(".")[0]][1]
        assert re.search(PETITIONS[193], f"Medida · {k} · fiabilidad")
    assert re.search(PETITIONS[193], "2. Cuerpo · Mano libre en la aceleración y el impacto: se pliega y no cruza")
    for k in ("impact.wrist_non_lateral", "extension.wrist_non_lateral"):
        assert all("encima" not in t and "debajo" not in t for t in TARGETS[k]) and "de lado" in by[k]["read"]


def test_the_elbow_at_the_finish_is_taught_and_the_forward_finish_is_told_as_not_from_tv():
    """#192, #216 (guía Ivanovic, hueco 9): «codo hacia la red y a la altura de la barbilla al terminar». Its height is
    seen from behind: a checkpoint with her value; the «hacia adelante» finish and the elbow pointing at the net are
    depth, told as not measurable from TV in «Aprende» and in the report, with the matrix row that says why."""
    import re

    from tennisbio.audit import PETITIONS, parse_matrix
    from tennisbio.explain import COACH, NOT_MEASURABLE
    from tennisbio.learn import CHECKS, LESSON, LESSON_CUE, NOT_FROM_TV, TARGETS, content

    k = "finish.elbow_dom_vs_shoulder"
    by = {p["key"]: p for ph in content()["phases"] for p in ph["checkpoints"]}
    assert k in by and k in TARGETS and k in CHECKS and k in COACH and k in LESSON_CUE and k in LESSON["finish"][1]
    assert any(w.startswith("Terminación «hacia adelante»") for w, _ in NOT_FROM_TV)
    assert any(t.startswith("Terminación «hacia adelante»") for t in NOT_MEASURABLE)
    rows = {r["element"]: r for r in parse_matrix()}
    assert rows["Terminación «hacia adelante» y codo apuntando a la red"]["status"] == "✘"
    assert rows["Codo al terminar: a la altura de la barbilla"]["ids"] == [k]
    for n in (192, 216):
        assert re.search(PETITIONS[n], f"Medida · {k} · fiabilidad")
        assert re.search(PETITIONS[n], "2. Cuerpo · Terminación «hacia adelante» y codo apuntando a la red")
    assert re.search(PETITIONS[190], "Medida · loaded.racket_tip_vs_head · fiabilidad")


def test_where_she_looks_in_the_ready_position_is_told_as_coach_advice_not_her_measure():
    """#189 (entrenadores, Olivari): the «how» of phase 1, «mirando la raqueta de la rival». The gaze is not seen from
    behind: «Aprende» gives it as a coach's advice among what TV does not show, pointing at the split step it does
    measure; the report says it is not measurable; the audit checks the matrix row «Mirada» and the split step."""
    import re

    from tennisbio.audit import PETITIONS
    from tennisbio.explain import NOT_MEASURABLE
    from tennisbio.learn import NOT_FROM_TV

    w, how = next((w, h) for w, h in NOT_FROM_TV if "raqueta de la rival" in w)
    assert "Consejo de entrenador" in how and "split step" in how
    assert any(t.startswith("Hacia dónde mira en la espera") for t in NOT_MEASURABLE)
    assert re.search(PETITIONS[189], "2. Cuerpo · Mirada")
    assert re.search(PETITIONS[189], "Medida · footwork.split_landing_vs_opp_s · fiabilidad")


@pytest.mark.skipif(not CHROMIUM.exists(), reason="sin navegador para la prueba de la web")
def test_the_matches_are_sentences_and_their_table_an_extra(tmp_path):
    """06-12 (the audit's «Tablas a la vista en Conclusiones», #9/#57): one clickable sentence per match (rival, round,
    date, strokes and doubtful ones) instead of a bare table; the table stays folded below as an extra; a click opens
    that match's strokes in the explorer, as the table row did."""
    from playwright.sync_api import sync_playwright

    for m in ("m1", "m2"):
        (tmp_path / m).mkdir()
        (tmp_path / m / "strokes.json").write_text(json.dumps(synthetic(30, seed=7 if m == "m1" else 8)), encoding="utf-8")
    html = build([Match("m1", None, Player("p", "P"), opponent="Rival Uno", round="QF", date="2026-03-01"),
                  Match("m2", None, Player("p", "P"), opponent="Rival Dos")], tmp_path)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=str(CHROMIUM), args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        pg.goto(html.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.evaluate("showTab('conclusiones')")
        rows = pg.evaluate("[...document.querySelectorAll('#match-list .mrow')].map(r => r.innerText)")
        bare = pg.evaluate("[...document.querySelectorAll('#tab-conclusiones table')].filter(t => t.offsetParent && "
                           "t.rows.length > 2 && !t.closest('details.extra')).length")
        folded = pg.evaluate("!!document.querySelector('details.extra #matches')")
        pg.evaluate("document.querySelectorAll('#match-list .mrow')[1].click()")
        pg.wait_for_timeout(200)
        chosen = pg.evaluate("document.getElementById('f-match').value")
        explorer = pg.evaluate("!document.getElementById('tab-explorador').hidden")
        b.close()
    assert len(rows) == 2 and rows[0].startswith("Contra Rival Uno") and "QF" in rows[0] and "golpes" in rows[0]
    assert bare == 0 and folded
    assert chosen == "1" and explorer
