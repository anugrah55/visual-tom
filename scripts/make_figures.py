"""README figures (light and dark): the probe design and the key results. Reads results/*.json and data/balanced."""
import json, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

OUT = Path("docs/assets"); OUT.mkdir(parents=True, exist_ok=True)
THEMES = {"light": dict(bg="#ffffff", ink="#191919", sub="#666666", grid="#e6e6e6", s1="#257de0", s2="#f47230"),
          "dark": dict(bg="#0d1117", ink="#efefef", sub="#9c9c9c", grid="#30363d", s1="#338ced", s2="#e76624")}
rer = json.loads(Path("results/rerun/rerun_summary.json").read_text())


def bars(ax, th, groups, a, b, la, lb, title, ymax=100):
    x = range(len(groups)); w = 0.38
    r1 = ax.bar([i - w / 2 - 0.01 for i in x], a, w, color=th["s1"], label=la, zorder=3)
    r2 = ax.bar([i + w / 2 + 0.01 for i in x], b, w, color=th["s2"], label=lb, zorder=3)
    for rr in (r1, r2):
        for r in rr:
            ax.text(r.get_x() + r.get_width() / 2, r.get_height() + 1.5, f"{r.get_height():.0f}", ha="center",
                    va="bottom", fontsize=15, color=th["ink"])
    ax.set_xticks(list(x)); ax.set_xticklabels(groups, fontsize=15, color=th["ink"])
    ax.set_ylim(0, ymax + 12); ax.set_yticks([0, 25, 50, 75, 100])
    ax.tick_params(axis="y", labelsize=13, colors=th["sub"]); ax.tick_params(axis="x", length=0)
    ax.grid(axis="y", color=th["grid"], zorder=0); ax.set_facecolor(th["bg"])
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_title(title, fontsize=18, color=th["ink"], loc="left", pad=14, fontweight="bold")
    ax.set_ylabel("accuracy (%)", fontsize=14, color=th["sub"])
    leg = ax.legend(fontsize=14, frameon=False, loc="upper left", ncol=2, bbox_to_anchor=(0, -0.16))
    for t in leg.get_texts(): t.set_color(th["ink"])


for mode, th in THEMES.items():
    # 1. text-only (no image): false belief vs true belief, original orientation
    fig, axs = plt.subplots(1, 2, figsize=(16, 6.2), facecolor=th["bg"], gridspec_kw={"wspace": 0.22})
    models = [("ministral", "Ministral-3-8B"), ("qwen72", "Qwen2.5-VL-72B"), ("qwen3b", "Qwen2.5-VL-3B")]
    fb = [rer[m]["balanced"]["cells"]["FB/orig"]["C"] for m, _ in models]
    tb = [rer[m]["balanced"]["cells"]["TB/orig"]["C"] for m, _ in models]
    bars(axs[0], th, [n for _, n in models], fb, tb, "false belief (paper's design)", "true belief (control)",
         "Story given as text only: models answer\nthe false-belief script either way")
    g = Path("results/grpo/grpo_summary.md").read_text().splitlines()
    def row(prefix):
        r = next(l for l in g if l.startswith(f"| {prefix}"))
        c = [x.strip() for x in r.split("|")]
        return float(c[3].split()[0]), float(c[4].split()[0])
    sets = [("all 600", "eval split"), ("held-out templates", "held-out\ntemplates"), ("condition A", "balanced set\n(paper seeds)")]
    vals = [row(p) for p, _ in sets]
    bars(axs[1], th, [n for _, n in sets], [v[0] for v in vals], [v[1] for v in vals], "Qwen2.5-VL-3B", "+ GRPO in VisualToM-Gym",
         "Image only, balanced answers:\nRL in the environment helps")
    axs[1].axhline(50, color=th["sub"], lw=1.5, ls=(0, (4, 3)), zorder=2)
    axs[1].text(2.66, 50, "fixed\nanswer", fontsize=12, color=th["sub"], ha="left", va="center", clip_on=False)
    fig.savefig(OUT / f"results-{mode}.png", dpi=110, bbox_inches="tight", facecolor=th["bg"])
    plt.close(fig)

    # 2. probe design: false belief vs true belief, same seed
    fig, axs = plt.subplots(2, 1, figsize=(16, 6.4), facecolor=th["bg"], gridspec_kw={"hspace": 0.32})
    for ax, (pid, lab) in zip(axs, [("s3_sally_anne_belief_003__fb_orig", "False belief (all 500 of the paper's probes): purple leaves, green moves the object.  Answer: left"),
                                     ("s3_sally_anne_belief_003__tb_orig", "True belief (our control): purple stays and watches the move.  Answer: right")]):
        ax.imshow(Image.open(f"data/balanced/images/{pid}.png")); ax.axis("off")
        ax.set_title(lab, fontsize=16, color=th["ink"], loc="left", pad=8)
    fig.text(0.125, 0.015, 'Question (both): "Where does the purple character believe the yellow object is, left or right?"',
             fontsize=15, color=th["sub"])
    fig.savefig(OUT / f"probes-{mode}.png", dpi=100, bbox_inches="tight", facecolor=th["bg"])
    plt.close(fig)
print("figures written")
