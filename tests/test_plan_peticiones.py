"""Every user request is in exactly one work package of the plan (config/plan_peticiones.yaml)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("real_status", ROOT / "src" / "tennisbio" / "real_status.py")
rs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rs)


def test_every_request_in_one_package():
    ids = [rid for rid, _, st in rs.registry() if st != "NO APLICA"]
    seen = [i for p in rs.packages().values() for i in p["peticiones"]]
    assert sorted(set(ids) - set(seen)) == []                       # none left out
    assert sorted({i for i in seen if seen.count(i) > 1}) == []      # none in two packages
    assert sorted(set(seen) - set(ids)) == []                       # no package names a request that is not there


def test_the_real_status_rejudges_requests_with_the_register_as_it_is_now():
    """05-12: a request closed in the register after the audit (#166, the X-factor) is judged again from the audit's own
    checks, without running the audit again; the request item the audit wrote with the old register is not used."""
    from tennisbio import real_status
    checks = [{"req": 3, "area": "Medidas", "name": f"Medida · loaded.x_factor · {w}", "status": "ok", "detail": ""}
              for w in ("fiabilidad", "cámara")]
    stale = {"req": 11, "area": "Peticiones", "name": "#166 X-factor", "status": "aviso", "detail": "registro de antes"}
    md, _ = real_status.render({"items": checks + [stale]})
    row = next(ln for ln in md.splitlines() if ln.startswith("| 166 |"))
    assert "registro de antes" not in row and "3 comprobado en salidas" in row
