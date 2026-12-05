"""#258 (05-12): a person's public record (Wikidata, open data, no account), to create her card from the name the match
gives. Measured before using it (05-12): 0.56 s for the 6 players of the analysed matches; height 6 of 6 (some in cm,
some in m), birth 6 of 6, country 6 of 6, hand 2 of 6, backhand 0 of 6. What it does not give (the hand, the backhand)
is asked, never guessed; a network error says so and gives nothing.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request

ENDPOINT = "https://query.wikidata.org/sparql"
AGENT = "tennisbio/0.1 (personal analysis tool)"
HANDS = {"Q3039938": "right", "Q789447": "left"}       # right-handedness, left-handedness (P552)
TENNIS_PLAYER = "Q10833314"
TENNIS_TOURNAMENT = "Q13219666"
# the surface's English label (hardcourt, grass court, clay court, carpet court) in the catalogue's words
SURFACE_WORDS = (("hard", "dura"), ("grass", "hierba"), ("clay", "tierra batida"), ("carpet", "moqueta"))


def _query(names: list[str]) -> str:
    vals = " ".join(json.dumps(n) + "@en" for n in names)
    return ("SELECT ?name ?p ?h ?hand ?dob ?ctyLabel WHERE { VALUES ?name { " + vals + " } ?p rdfs:label ?name; "
            f"wdt:P106 wd:{TENNIS_PLAYER}. OPTIONAL {{ ?p wdt:P2048 ?h }} OPTIONAL {{ ?p wdt:P552 ?hand }} "
            "OPTIONAL { ?p wdt:P569 ?dob } OPTIONAL { ?p wdt:P1532 ?cty } "
            'SERVICE wikibase:label { bd:serviceParam wikibase:language "es,en". } }')


def _fetch(query: str, timeout: float = 20.0) -> dict:
    url = ENDPOINT + "?" + urllib.parse.urlencode({"query": query})
    req = urllib.request.Request(url, headers={"Accept": "application/sparql-results+json", "User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def height_m(value: str | None) -> float | None:
    """Wikidata gives the height in cm or in m (Gauff 1.75, Rybakina 184): in metres, or None when not a height."""
    try:
        v = float(value)
    except (TypeError, ValueError):  # esperado: a value that is not a number is no height
        return None
    v = v / 100 if v > 3 else v
    return round(v, 2) if 1.2 <= v <= 2.3 else None


def buscar(names: list[str], fetch=_fetch) -> dict:
    """{name: {"height_m", "hand", "birth", "country", "wikidata", "falta": [...]}} for the names found; {"error": why}
    when the source cannot be read."""
    names = [n.strip() for n in names if n and n.strip()]
    if not names:
        return {}
    try:
        rows = fetch(_query(names)).get("results", {}).get("bindings", [])
    except Exception as e:  # esperado: no network or the source down; said, never a made-up card  # noqa: BLE001
        return {"error": f"no se pudo leer la ficha pública ({type(e).__name__})"}
    out: dict = {}
    for b in rows:
        n = b.get("name", {}).get("value")
        if not n:
            continue
        c = out.setdefault(n, {"wikidata": b.get("p", {}).get("value", "").rsplit("/", 1)[-1]})
        h = height_m(b.get("h", {}).get("value"))
        if h and "height_m" not in c:
            c["height_m"] = h
        hand = HANDS.get(b.get("hand", {}).get("value", "").rsplit("/", 1)[-1])
        if hand and "hand" not in c:
            c["hand"] = hand
        if b.get("dob") and "birth" not in c:
            c["birth"] = b["dob"]["value"][:10]
        if b.get("ctyLabel") and "country" not in c:
            c["country"] = b["ctyLabel"]["value"]
    for c in out.values():
        c["falta"] = [k for k in ("height_m", "hand", "backhand") if k not in c]   # the backhand is never in it
    return out


def buscar_una(name: str, fetch=_fetch) -> dict:
    """One person's card for the window ({"ok": False, "motivo"} when not found or unreadable)."""
    r = buscar([name], fetch)
    if "error" in r:
        return {"ok": False, "motivo": r["error"]}
    c = r.get(name.strip())
    if not c:
        return {"ok": False, "motivo": f"«{name}» no está en la ficha pública como tenista: se rellena a mano"}
    return {"ok": True, "name": name.strip(), "fuente": "Wikidata", **c}


def _tournament_query(name: str) -> str:
    """The tournament's surface now: the statements without an end date (the US Open was on grass and clay once)."""
    return ("SELECT ?t ?surfLabel WHERE { ?t rdfs:label " + json.dumps(name) + "@en; "
            f"wdt:P31/wdt:P279* wd:{TENNIS_TOURNAMENT}. "
            "OPTIONAL { ?t p:P765 ?st. ?st ps:P765 ?surf. FILTER NOT EXISTS { ?st pq:P582 ?end } } "
            'SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }')


def torneo(name: str, fetch=_fetch) -> dict:
    """#258 (05-12): a tournament's card from the same open source: its surface now. Measured before using it (05-12):
    0.4 s; the current surface of 8 of 8 tournaments (US Open, Miami, Indian Wells, Wimbledon, Roland Garros,
    Australian Open, Dubai, China Open); the dates of each edition in 0 of 10 editions of 2025-2026, so the match's date
    comes from the file name or from her, never from here. {"ok": False, "motivo"} when not found or unreadable."""
    name = (name or "").strip()
    if not name:
        return {"ok": False, "motivo": "sin torneo"}
    try:
        rows = fetch(_tournament_query(name)).get("results", {}).get("bindings", [])
    except Exception as e:  # esperado: no network or the source down; said, never a made-up surface  # noqa: BLE001
        return {"ok": False, "motivo": f"no se pudo leer la ficha pública ({type(e).__name__})"}
    if not rows:
        return {"ok": False, "motivo": f"«{name}» no está en la ficha pública como torneo de tenis"}
    found = {w for b in rows for k, w in SURFACE_WORDS if k in b.get("surfLabel", {}).get("value", "").lower()}
    out = {"ok": True, "torneo": name, "fuente": "Wikidata",
           "wikidata": rows[0].get("t", {}).get("value", "").rsplit("/", 1)[-1]}
    if len(found) == 1:                      # two surfaces at once (two items with the name): none said
        out["superficie"] = found.pop()
    return out
