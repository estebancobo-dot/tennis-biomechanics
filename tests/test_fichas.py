"""#258 (05-12): her card from the public record (Wikidata): units made one, the hand read, the backhand always asked,
a network error said and no card made up."""
from tennisbio.app import fichas


def _b(name, h=None, hand=None, dob=None, cty=None):
    row = {"name": {"value": name}, "p": {"value": "http://www.wikidata.org/entity/Q1"}}
    if h:
        row["h"] = {"value": h}
    if hand:
        row["hand"] = {"value": f"http://www.wikidata.org/entity/{hand}"}
    if dob:
        row["dob"] = {"value": dob}
    if cty:
        row["ctyLabel"] = {"value": cty}
    return row


def test_cards_from_the_public_record():
    rows = [_b("Elena Rybakina", "184", "Q3039938", "1999-06-17T00:00:00Z", "Kazajistán"), _b("Coco Gauff", "1.75")]
    r = fichas.buscar(["Elena Rybakina", "Coco Gauff", "Nadie"], fetch=lambda q: {"results": {"bindings": rows}})
    assert r["Elena Rybakina"]["height_m"] == 1.84 and r["Elena Rybakina"]["hand"] == "right"
    assert r["Elena Rybakina"]["birth"] == "1999-06-17" and r["Elena Rybakina"]["falta"] == ["backhand"]
    assert r["Coco Gauff"]["height_m"] == 1.75 and r["Coco Gauff"]["falta"] == ["hand", "backhand"]
    assert "Nadie" not in r
    assert fichas.height_m("900") is None and fichas.height_m(None) is None       # not a person's height


def test_errors_are_said_never_a_made_up_card():
    def down(q):
        raise OSError("sin red")
    assert "error" in fichas.buscar(["X"], fetch=down)
    assert fichas.buscar_una("X", fetch=down)["ok"] is False
    none = fichas.buscar_una("Nadie", fetch=lambda q: {"results": {"bindings": []}})
    assert none["ok"] is False and "a mano" in none["motivo"]
    ok = fichas.buscar_una("Coco Gauff", fetch=lambda q: {"results": {"bindings": [_b("Coco Gauff", "175")]}})
    assert ok["ok"] and ok["fuente"] == "Wikidata" and ok["height_m"] == 1.75
