"""Write the balanced probe set: false/true belief x original/mirrored for the true-belief templates, plus the
mirrored sally_anne_reality, 50 seeds each, rendered with the paper's generator.

  python scripts/build_balanced.py --out data/balanced
"""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "env"))
from vtom.probes import TB_TEMPLATES, BalancedGenerator, finalize  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--out", default="data/balanced"); ap.add_argument("--variants", type=int, default=50)
ap.add_argument("--start", type=int, default=0, help="first variant index (the paper uses 0-49)")
a = ap.parse_args()
out = Path(a.out); (out / "images").mkdir(parents=True, exist_ok=True)
gen = BalancedGenerator(a.variants); probes = []
cells = [(t, b, m) for t in TB_TEMPLATES for b in ("false", "true") for m in (False, True)]
cells += [("sally_anne_reality", "false", False), ("sally_anne_reality", "false", True)]
for t, b, m in cells:
    for v in range(a.start, a.start + a.variants):
        img, meta = gen.build(t, v, belief=b, mirror=m)
        meta["image_path"] = f"images/{meta['id']}.png"
        img.save(out / meta["image_path"])
        probes.append(meta)
finalize(probes)
(out / "probes.json").write_text(json.dumps(probes, indent=1))
print(len(probes), "probes ->", out)
