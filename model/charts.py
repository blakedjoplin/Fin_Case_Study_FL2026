"""Render the LinkedIn images: hero bar chart and life-by-return heatmap.

Run:  python model/charts.py      -> writes assets/hero-revenue-needed.png
                                         assets/heatmap-life-vs-return.png
"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
from breakeven import CAPEX_B, CLOUD_RUN_RATE_B, breakeven_cf, revenue_needed  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

INK, MUTED, GRID = "#1f1f1e", "#6b6a65", "#e1e0d9"
BLUE, BLUE_LIGHT, GRAY = "#2a78d6", "#85b7eb", "#b4b2a9"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK,
                     "text.parse_math": False})

CREDIT = ("Blake Joplin & [Partner] · FIN 3010, Saint Louis University · "
          "Sources: Q3 2026 earnings releases and calls (Oct 2026)")


def hero() -> None:
    cf = breakeven_cf(CAPEX_B, 0.10, 6)
    rows = [
        ("AWS + Google Cloud + Azure\nrevenue today (Q3 2026 × 4)", CLOUD_RUN_RATE_B, GRAY),
        ("New revenue needed per year\nat a 60% EBITDA margin", revenue_needed(cf, CAPEX_B, 6, 0.60), BLUE_LIGHT),
        ("…at a 50% margin", revenue_needed(cf, CAPEX_B, 6, 0.50), BLUE),
        ("…at a 40% margin", revenue_needed(cf, CAPEX_B, 6, 0.40), BLUE_LIGHT),
    ]
    fig, ax = plt.subplots(figsize=(8, 5.4), dpi=200)
    fig.subplots_adjust(left=0.33, right=0.95, top=0.76, bottom=0.17)
    labels = [r[0] for r in rows][::-1]
    vals = [r[1] for r in rows][::-1]
    cols = [r[2] for r in rows][::-1]
    bars = ax.barh(labels, vals, color=cols, height=0.56)
    for b, v in zip(bars, vals):
        ax.text(v + 6, b.get_y() + b.get_height() / 2, f"${v:,.0f}B",
                va="center", fontsize=11, color=INK, fontweight="bold")
    ax.set_xlim(0, 520)
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:.0f}B")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0, labelsize=10)
    fig.text(0.04, 0.93, "Big Tech's 2026 AI spending needs $300–450B\nof new revenue every year to break even",
             fontsize=15, fontweight="bold", va="top")
    fig.text(0.04, 0.815, f"${CAPEX_B:.0f}B of 2026 capex · 10% required return · 6-year server life "
             f"→ ${cf:.0f}B a year of after-tax cash flow (NPV = 0)", fontsize=9, color=MUTED)
    fig.text(0.04, 0.075, "Back-of-the-envelope NPV, not a forecast. Treats 2026 capex as one project; "
             "margin and life are assumptions.", fontsize=7.5, color=MUTED)
    fig.text(0.04, 0.04, CREDIT, fontsize=7.5, color=MUTED)
    fig.savefig(OUT / "hero-revenue-needed.png", facecolor="white")
    plt.close(fig)


def heatmap() -> None:
    rates = [0.08, 0.10, 0.12]
    lives = [3, 4, 5, 6, 25]
    grid = [[breakeven_cf(CAPEX_B, r, n) for n in lives] for r in rates]
    fig, ax = plt.subplots(figsize=(8, 5), dpi=200)
    fig.subplots_adjust(left=0.14, right=0.96, top=0.74, bottom=0.18)
    im = ax.imshow(grid, cmap="Blues", vmin=40, vmax=320, aspect="auto")
    for i, row in enumerate(grid):
        for j, v in enumerate(row):
            ax.text(j, i, f"${v:.0f}B", ha="center", va="center", fontsize=12, fontweight="bold",
                    color="white" if v > 200 else "#0c447c")
    ax.set_xticks(range(len(lives)), [f"{n} yrs" for n in lives])
    ax.set_yticks(range(len(rates)), [f"{r:.0%}" for r in rates])
    ax.set_xlabel("Useful life of the investment")
    ax.set_ylabel("Required return")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    for j in (2, 3):
        ax.add_patch(plt.Rectangle((j - 0.5, -0.5), 1, 3, fill=False, ec=INK, lw=1.6))
    fig.text(0.04, 0.93, "How long the servers last matters more than the required return",
             fontsize=14, fontweight="bold", va="top")
    fig.text(0.04, 0.86, f"Annual after-tax cash flow that makes NPV = 0 on ${CAPEX_B:.0f}B of 2026 capex.\n"
             "Outlined: the 5–6 year server lives the companies book.", fontsize=9, color=MUTED, va="top")
    fig.text(0.04, 0.04, CREDIT, fontsize=7.5, color=MUTED)
    fig.savefig(OUT / "heatmap-life-vs-return.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    hero()
    heatmap()
    print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
