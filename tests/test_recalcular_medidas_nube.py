"""06-12 (task #44): the cloud's «measures from the saved windows» (scripts/recalcular_medidas_nube.py)."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("recalc", ROOT / "scripts" / "recalcular_medidas_nube.py")
recalc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(recalc)


def test_window_caches_with_todays_key_and_the_verdict(tmp_path):
    w = tmp_path / "windows"
    w.mkdir()
    for f in ("w1.mp4", "w2.mp4", "w1_abc.npz", "w2_abc_far.npz", "w3_old.npz", "w1_ball.npy"):
        (w / f).write_bytes(b"x")
    c = recalc.window_caches(w, "abc")
    assert c == {"clips": 2, "caches_now": 2, "caches_other": 1}
    assert recalc.verdict({"video": True, **c}) == "desde la caché"
    # every cache made by other code: each window would be posed again (refused unless --permitir-pose)
    assert recalc.verdict({"video": True, **recalc.window_caches(w, "zzz")}) == "pose otra vez"
    assert recalc.verdict({"video": False, **c}) == "sin vídeo"
    assert recalc.verdict({"video": True, **recalc.window_caches(tmp_path / "none", "abc")}) == "sin ventanas"


def test_a_probe_runs_nothing_and_writes_its_report(tmp_path, monkeypatch):
    """With no analysed match the probe writes an empty report and succeeds (the cloud reads it the same way)."""
    import tennisbio.config as config
    monkeypatch.setattr(recalc, "load_config", lambda: {**config.load_config(), "paths": {"output": str(tmp_path / "o")}})
    monkeypatch.setattr(recalc, "load_matches", lambda cfg: [])
    out = tmp_path / "r" / "medidas.json"
    assert recalc.main(["--sondear", "--out", str(out)]) == 0
    import json
    assert json.loads(out.read_text(encoding="utf-8"))["partidos"] == {}
