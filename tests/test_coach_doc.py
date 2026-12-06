"""#217 (06-12): the coaches' checklist (docs/aprendido_entrenadores.md §2) and its priorities (§4) stay true to the code."""
import re
from pathlib import Path

DOC = Path("docs/aprendido_entrenadores.md")


def _section(n: int) -> str:
    t = DOC.read_text(encoding="utf-8")
    return t.split(f"\n## {n}.")[1].split("\n## ")[0]


def test_every_key_a_done_row_cites_exists_in_the_code():
    """Each row marked ✔ in §2 names keys (`phase.key`, `class.key`, `stroke.key`, ...): each one is in the code, so a
    point said to be measured is measured."""
    code = "\n".join(f.read_text(encoding="utf-8") for f in Path("src/tennisbio").glob("*.py"))
    rows = [r for r in _section(2).splitlines() if r.startswith("| ") and "| ✔ |" in r]
    assert len(rows) >= 30
    missing = []
    for r in rows:
        for k in re.findall(r"`([a-z_]+(?:\.[a-z_0-9]+)?)`", r.split("| ✔ |")[1]):
            if k.split(".")[-1] not in code:
                missing.append(k)
    assert not missing, missing


def test_every_priority_has_its_state_today():
    rows = [r for r in _section(4).splitlines() if re.match(r"\| \d+ \|", r)]
    assert len(rows) == 15
    assert all(re.search(r"\| (✔|◐|✘)[^|]*\|$", r) for r in rows)
