"""Write N VisualToM-Gym episodes of a split as a probe file for scripts/run_eval.py (images + paper prompts).

  python scripts/build_split.py --split eval --n 600 --out data/eval600
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "env"))
from vtom.core import SPLITS, build_episode, sample_spec  # noqa: E402
from vtom.probes import BalancedGenerator  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--split", default="eval"); ap.add_argument("--n", type=int, default=600)
ap.add_argument("--out", required=True)
a = ap.parse_args()
out = Path(a.out); (out / "images").mkdir(parents=True, exist_ok=True)
gen = BalancedGenerator(); probes = []
lo, _ = SPLITS[a.split]
for s in range(lo, lo + a.n):
    spec = sample_spec(s, a.split)
    img, p = build_episode(spec, gen)
    p["id"] = f"{a.split}-{s}__{p['id']}"; p["image_path"] = f"images/{p['id']}.png"; p["split"] = a.split
    p["heldout_template"] = spec["template"] in ("sally_anne_search", "perspectives_differ")
    img.save(out / p["image_path"]); probes.append(p)
(out / "probes.json").write_text(json.dumps(probes, indent=1))
print(len(probes), "episodes ->", out)
