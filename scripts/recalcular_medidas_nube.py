"""06-12 (task #44): the measures of the matches already analysed, again with today's code, from what each window
already saved (pose, ball, racket): the cloud's «medidas desde la caché» (the PC's auto_cycle / recompute_measures).

A new measure (e.g. the noise of contact_vs_top, #184) reaches the analysed matches only when their fine pass runs again;
re-analysing a match from scratch costs GPU hours and the user's approval. Here only the fine passes run (`upstream`
off: the cheap pass and the identity are read as they are), and each window's pose, ball and racket come from its
cache when its key (stages.window_cache_key: models, settings and the code that made them) is today's.

--sondear: nothing runs; per match, whether its video is still there, how many windows have their cache with today's
key (and with another one), and which fine passes are stale. A match whose windows have no cache with today's key
would pose every window again: it is refused unless --permitir-pose.

    uv run python scripts/recalcular_medidas_nube.py --sondear --out <json>
    uv run python scripts/recalcular_medidas_nube.py --out <json> [--partidos id1,id2]
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tennisbio import layout, pipeline, stages  # noqa: E402,F401  (registers the stages)
from tennisbio.catalog import load_matches  # noqa: E402
from tennisbio.config import load_config  # noqa: E402

FINE = ("fine", "fine_opponent", "fine_doubtful")
HEAVY = (".npz", ".npy", ".mp4")


def window_caches(wdir: Path, key: str) -> dict:
    """Window clips and caches of a match folder: clips (.mp4), caches with today's key (`<clip>_<key>.npz`, its far
    variant `_<key>_far.npz`) and caches with any other key (made by other code or settings: not reused)."""
    files = [f.name for f in wdir.iterdir() if f.is_file()] if wdir.is_dir() else []
    npz = [f for f in files if f.endswith(".npz")]
    now = [f for f in npz if f.endswith(f"_{key}.npz") or f.endswith(f"_{key}_far.npz")]
    return {"clips": sum(f.endswith(".mp4") for f in files), "caches_now": len(now), "caches_other": len(npz) - len(now)}


def verdict(info: dict) -> str:
    """«sin vídeo» / «sin ventanas» / «pose otra vez» (no cache with today's key) / «desde la caché»."""
    if not info["video"]:
        return "sin vídeo"
    if not info["clips"] and not info["caches_now"] and not info["caches_other"]:
        return "sin ventanas"
    if not info["caches_now"]:
        return "pose otra vez"
    return "desde la caché"


def probe(ctx, cfg) -> dict:
    m = pipeline.load_manifest(ctx.dir)
    info = {"video": Path(str(ctx.video)).exists(), **window_caches(ctx.dir / "windows", stages.window_cache_key(cfg))}
    stale = []
    for name in FINE:
        if name in m:
            try:
                if m[name].get("fingerprint") != pipeline.fingerprint(name, ctx, m):
                    stale.append(name)
            except Exception as e:  # esperado: the video gone (its fingerprint reads it): said, not counted as stale
                info.setdefault("avisos", []).append(f"{name}: {type(e).__name__}: {str(e)[:120]}")
    info["desfasadas"] = stale
    info["veredicto"] = verdict(info)
    return info


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--partidos", default="", help="ids separados por comas (por defecto, todos los analizados)")
    ap.add_argument("--sondear", action="store_true")
    ap.add_argument("--permitir-pose", action="store_true")
    a = ap.parse_args(argv)
    cfg = load_config()
    out_root = Path(cfg.get("paths", {}).get("output", "output"))
    want = {x for x in a.partidos.split(",") if x}
    res = {"sondeo": a.sondear, "inicio": time.strftime("%Y-%m-%d %H:%M:%S"), "partidos": {}}
    for m in load_matches(cfg):
        d = layout.dir_of(out_root, m, cfg)
        if (want and m.id not in want) or not (d / "manifest.json").exists() or "fine" not in pipeline.load_manifest(d):
            continue
        ctx = pipeline.Context(m, cfg, d)
        info = probe(ctx, cfg)
        res["partidos"][m.id] = info
        print(f"{m.id}: {info['veredicto']}; ventanas {info['clips']}, cachés de hoy {info['caches_now']}, de otro código "
              f"{info['caches_other']}; desfasadas: {', '.join(info['desfasadas']) or 'ninguna'}", flush=True)
        if a.sondear or info["veredicto"] in ("sin vídeo", "sin ventanas"):
            continue
        if info["veredicto"] == "pose otra vez" and not a.permitir_pose:
            info["resultado"] = "no se recalcula: ninguna ventana tiene su pose con la clave de hoy (--permitir-pose)"
            continue
        wdir = d / "windows"
        before = {f.name for f in wdir.iterdir()} if wdir.is_dir() else set()
        t0 = time.time()
        try:
            done = pipeline.run(ctx, [n for n in FINE if n in pipeline.load_manifest(d)], upstream=False)
            info["resultado"] = "hecho"
            info["etapas"] = done
        except Exception as e:  # esperado: one match never stops the others; said in its result
            info["resultado"] = f"error: {type(e).__name__}: {str(e)[:300]}"
        info["segundos"] = round(time.time() - t0)
        new = sorted({f.name for f in wdir.iterdir()} - before) if wdir.is_dir() else []
        info["ficheros_nuevos"] = [f for f in new if f.endswith(HEAVY)][:20]
        info["ventanas_rehechas"] = sum(f.endswith(".npz") for f in new)
        print(f"  {info['resultado']} en {info['segundos']} s; ventanas rehechas desde el vídeo: {info['ventanas_rehechas']}",
              flush=True)
    res["fin"] = time.strftime("%Y-%m-%d %H:%M:%S")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    bad = [k for k, v in res["partidos"].items() if str(v.get("resultado", "")).startswith("error")]
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
