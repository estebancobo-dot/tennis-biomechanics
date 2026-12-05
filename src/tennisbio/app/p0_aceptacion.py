"""P0.6 (05-12, #313): the application's acceptance measured, not judged by hand (docs/p0_plan.md §4): the first screen
in under FIRST_MS, every change of screen in under SWITCH_MS, each main task in at most its clicks from the home screen,
no page error and nothing wider than the window (1280 px; the application is for the PC's screen, #301).

    uv run python -m tennisbio.app.p0_aceptacion            # the example data; a JSON with the measures and the faults
"""
from __future__ import annotations

import json
import sys
import time

FIRST_MS, SWITCH_MS = 2000, 300
# the main tasks of docs/p0_plan.md §4, as the clicks a person makes from the home screen
TASKS = {
    "añadir un partido": ['[data-go="partidos"]', "[data-add]"],
    "ver cómo pega la derecha en una situación": ["[data-open]", "[data-sit]"],
    "ver un golpe en vídeo con sus medidas": ["[data-open]", '[data-tab="golpes"]', "[data-stroke]"],
    "comparar dos golpes": ["[data-open]", '[data-tab="mas"]', '[data-sub="comparar"]'],
    "pausar la cola": ['[data-go="cola"]', '[data-pc="pausar"]'],
}
MAX_CLICKS = 3
# a click and the two frames after it: the screen has been drawn
_CLICK = """async sel => { const el = document.querySelector(sel); if (!el) return -1; const t = performance.now(); el.click();
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); return performance.now() - t; }"""


def medir(html: str, width: int = 1280, height: int = 800) -> dict:
    """The measures of the page (the application's HTML, p0_app.pagina) and the faults against the budgets."""
    from playwright.sync_api import sync_playwright

    out: dict = {"primera_ms": None, "cambio_ms": {}, "tareas": {}, "errores": [], "desborde_px": 0, "fallos": []}
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        p = b.new_page(viewport={"width": width, "height": height})
        p.on("pageerror", lambda e: out["errores"].append(str(e)[:200]))
        t = time.perf_counter()
        p.set_content('<!doctype html><html><head><meta charset="utf-8"></head><body>' + html + "</body></html>")
        p.wait_for_selector("nav.side")
        out["primera_ms"] = round((time.perf_counter() - t) * 1000)
        for go in p.eval_on_selector_all("[data-go]", "els => els.map(e => e.dataset.go)"):
            out["cambio_ms"][go] = round(p.evaluate(_CLICK, f'[data-go="{go}"]'))
            out["desborde_px"] = max(out["desborde_px"], p.evaluate("() => document.documentElement.scrollWidth - innerWidth"))
        for name, steps in TASKS.items():
            p.evaluate("() => location.hash = 'inicio'")
            p.wait_for_timeout(100)
            done, slow = 0, 0.0
            for sel in steps:
                ms = p.evaluate(_CLICK, sel)
                if ms < 0:
                    break
                done += 1
                slow = max(slow, ms)
            out["tareas"][name] = {"clics": len(steps), "hechos": done, "ms_max": round(slow)}
        b.close()
    f = out["fallos"]
    if out["primera_ms"] > FIRST_MS:
        f.append(f"primera pantalla en {out['primera_ms']} ms (máximo {FIRST_MS})")
    f += [f"cambiar a «{k}» en {v} ms (máximo {SWITCH_MS})" for k, v in out["cambio_ms"].items() if v > SWITCH_MS]
    for k, v in out["tareas"].items():
        if v["hechos"] < v["clics"]:
            f.append(f"«{k}»: se queda en el clic {v['hechos'] + 1} de {v['clics']} (falta lo que pulsar)")
        elif v["clics"] > MAX_CLICKS:
            f.append(f"«{k}»: {v['clics']} clics (máximo {MAX_CLICKS})")
    if out["errores"]:
        f.append(f"{len(out['errores'])} errores de la página: {out['errores'][0]}")
    if out["desborde_px"] > 0:
        f.append(f"más ancha que la ventana: {out['desborde_px']} px")
    return out


def main() -> int:
    from tennisbio.app import p0_app

    r = medir(p0_app.pagina(p0_app.ejemplo()))
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 1 if r["fallos"] else 0


if __name__ == "__main__":
    sys.exit(main())
