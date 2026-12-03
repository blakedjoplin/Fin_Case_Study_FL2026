"""Render the LinkedIn images.

Run:  python model/charts.py
  assets/hero-revenue-needed.png           wide, 1600x1080
  assets/hero-revenue-needed-portrait.png  LinkedIn feed portrait, 1080x1350
  assets/heatmap-life-vs-return.png        sensitivity grid

Set PARTNER below once known.
"""
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).parent))
from breakeven import (CLOUD_CAPEX_B, CLOUD_RUN_RATE_B, AWS_EBITDA_MARGIN,  # noqa: E402
                       breakeven_cf, scenarios)

PARTNER = "Gianni Herdlick"   # add last name when known
OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

INK, MUTED, GRID = "#1f1f1e", "#6b6a65", "#e1e0d9"
BLUE, BLUE_LIGHT, GRAY, RED = "#2a78d6", "#85b7eb", "#b4b2a9", "#d03b3b"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": INK, "text.parse_math": False})

CREDIT = f"Blake Joplin & {PARTNER} · FIN 3010, Saint Louis University"
SOURCES = "Sources: company Q3 2026 earnings releases, calls and 10-Qs/10-Ks (Oct 2026)"
_S = scenarios()
LO, HI = _S[0][2], _S[2][2]
PCT = f"{LO / CLOUD_RUN_RATE_B:.0%}–{HI / CLOUD_RUN_RATE_B:.0%}".replace("%–", "–")
TITLE = f"Big Tech's 2026 capex needs ${LO:.0f}–{HI:.0f}B\nof new revenue a year for six years"
SUB = (f"${CLOUD_CAPEX_B:.0f}B of 2026 capex (Amazon, Alphabet, Microsoft) at a 10% required return.\n"
       f"That's {PCT} of what AWS, Google Cloud and Azure earn today.")
FOOT = ("Back-of-the-envelope NPV, not a forecast. One year of capex as one project; "
        "after year 6 only the buildings share (~$45B/yr) remains.")


def _rows():
    s = scenarios()
    return [
        ("AWS + Google Cloud + Azure\nrevenue today (Q3 2026 × 4)", CLOUD_RUN_RATE_B, GRAY),
        (f"Needed: AWS's margin ({AWS_EBITDA_MARGIN:.0%}),\n65% servers 6 yrs, 35% bldgs 25 yrs", s[0][2], BLUE_LIGHT),
        ("Needed: AWS's margin,\neverything lasts 6 yrs", s[1][2], BLUE),
        ("Needed: 40% margin,\neverything lasts 6 yrs", s[2][2], BLUE_LIGHT),
    ]


def _bars(ax, rows, label_size, xmax=520):
    labels = [r[0] for r in rows][::-1]
    vals = [r[1] for r in rows][::-1]
    cols = [r[2] for r in rows][::-1]
    bars = ax.barh(labels, vals, color=cols, height=0.58)
    for b, v in zip(bars, vals):
        ax.text(v + xmax * 0.012, b.get_y() + b.get_height() / 2, f"${v:,.0f}B",
                va="center", fontsize=label_size + 1, color=INK, fontweight="bold")
    ax.set_xlim(0, xmax)
    ax.xaxis.set_major_formatter(lambda v, _: f"${v:.0f}B")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0, labelsize=label_size)


def hero_wide() -> None:
    fig, ax = plt.subplots(figsize=(8, 5.4), dpi=200)
    fig.subplots_adjust(left=0.36, right=0.95, top=0.70, bottom=0.19)
    _bars(ax, _rows(), 9.5)
    fig.text(0.04, 0.95, TITLE, fontsize=15, fontweight="bold", va="top")
    fig.text(0.04, 0.81, SUB, fontsize=9, color=MUTED, va="top")
    fig.text(0.04, 0.085, FOOT, fontsize=7, color=MUTED)
    fig.text(0.04, 0.05, CREDIT + " · " + SOURCES, fontsize=7, color=MUTED)
    fig.savefig(OUT / "hero-revenue-needed.png", facecolor="white")
    plt.close(fig)


def hero_portrait() -> None:
    fig, ax = plt.subplots(figsize=(5.4, 6.75), dpi=200)   # 1080 x 1350
    fig.subplots_adjust(left=0.45, right=0.92, top=0.68, bottom=0.2)
    _bars(ax, _rows(), 8, xmax=600)
    ax.set_xticks([0, 200, 400])
    fig.text(0.06, 0.955, TITLE, fontsize=13.5, fontweight="bold", va="top")
    fig.text(0.06, 0.845,
             f"${CLOUD_CAPEX_B:.0f}B of 2026 capex (Amazon, Alphabet,\nMicrosoft) at a 10% required return.\n"
             f"That's {PCT} of what AWS, Google Cloud\nand Azure earn today.",
             fontsize=8.5, color=MUTED, va="top")
    fig.text(0.06, 0.12, "Back-of-the-envelope NPV, not a forecast.\nLives and margins are assumptions.",
             fontsize=7, color=MUTED, va="top")
    fig.text(0.06, 0.06, CREDIT + "\n" + SOURCES, fontsize=6.3, color=MUTED, va="top")
    fig.savefig(OUT / "hero-revenue-needed-portrait.png", facecolor="white")
    plt.close(fig)


def heatmap() -> None:
    rates = [0.08, 0.10, 0.12]
    lives = [3, 4, 5, 6, 25]
    grid = [[breakeven_cf(CLOUD_CAPEX_B, r, n) for n in lives] for r in rates]
    fig, ax = plt.subplots(figsize=(8, 5), dpi=200)
    fig.subplots_adjust(left=0.14, right=0.96, top=0.72, bottom=0.18)
    ax.imshow(grid, cmap="Blues", vmin=30, vmax=260, aspect="auto")
    for i, row in enumerate(grid):
        for j, v in enumerate(row):
            ax.text(j, i, f"${v:.0f}B", ha="center", va="center", fontsize=12, fontweight="bold",
                    color="white" if v > 160 else "#0c447c")
    ax.set_xticks(range(len(lives)), [f"{n} yrs" for n in lives])
    ax.set_yticks(range(len(rates)), [f"{r:.0%}" for r in rates])
    ax.set_xlabel("Useful life of the investment")
    ax.set_ylabel("Required return")
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    for j in (2, 3):
        ax.add_patch(plt.Rectangle((j - 0.5, -0.5), 1, 3, fill=False, ec=INK, lw=1.6))
    fig.text(0.04, 0.93, "Within typical ranges, server life matters more than the required return",
             fontsize=14, fontweight="bold", va="top")
    fig.text(0.04, 0.86, f"Annual after-tax cash flow that makes NPV = 0 on ${CLOUD_CAPEX_B:.0f}B of 2026 capex "
             "(Amazon, Alphabet, Microsoft).\nOutlined: 5–6 years, the typical server lives in these companies' 10-Ks.",
             fontsize=9, color=MUTED, va="top")
    fig.text(0.04, 0.04, CREDIT + " · " + SOURCES, fontsize=7, color=MUTED)
    fig.savefig(OUT / "heatmap-life-vs-return.png", facecolor="white")
    plt.close(fig)


def multiyear_chart() -> None:
    from breakeven import multi_year, default_vintages, CAPEX_2025_B, LAST_VINTAGE, GROWTH_AFTER_2026
    vint = default_vintages()
    data = multi_year(vint)
    years = list(data)
    ramp = ["#cfe2f7", "#85b7eb", "#378add", "#185fa5", "#0c447c", "#042c53"]
    shades = {v: ramp[i] for i, v in enumerate(vint)}
    def lab(v):
        if v == 2025: return f"2025 (${vint[v]:.0f}B, actual)"
        if v == 2026: return f"2026 (${vint[v]:.0f}B, guidance)"
        return f"{v} (${vint[v]:.0f}B, assumed)"
    fig, ax = plt.subplots(figsize=(8, 5.4), dpi=200)
    fig.subplots_adjust(left=0.1, right=0.97, top=0.73, bottom=0.2)
    bottom = [0.0] * len(years)
    for v in vint:
        vals = [data[y][v] for y in years]
        ax.bar([str(y)[2:] if i else str(y) for i, y in enumerate(years)], vals, bottom=bottom, color=shades[v],
               width=0.68, label=lab(v), edgecolor="white", linewidth=0.8)
        bottom = [b + x for b, x in zip(bottom, vals)]
    for i, tot in enumerate(bottom):
        ax.text(i, tot + 12, f"{tot:.0f}", ha="center", fontsize=7, color=INK, fontweight="bold")
    ax.axhline(CLOUD_RUN_RATE_B, color=MUTED, lw=1.2, ls="--",
               label=f"AWS + Google Cloud + Azure revenue today (${CLOUD_RUN_RATE_B:.0f}B)")
    peak = max(bottom)
    ax.set_ylim(0, peak * 1.12)
    ax.yaxis.set_major_formatter(lambda v, _: f"${v:.0f}B")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, labelsize=8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=3, frameon=False, fontsize=7)
    peak_years = [y for y, t in zip(years, bottom) if round(t) == round(peak)]
    span = f"{peak_years[0]}–{str(peak_years[-1])[2:]}" if len(peak_years) > 1 else str(peak_years[0])
    growth = "flat" if GROWTH_AFTER_2026 == 0 else f"growing {GROWTH_AFTER_2026:.0%} a year"
    fig.text(0.04, 0.95, f"Five years of spending: the need peaks at\n${peak:.0f}B of new revenue a year ({span})",
             fontsize=14, fontweight="bold", va="top")
    fig.text(0.04, 0.82, f"Revenue Amazon, Alphabet and Microsoft's 2025–{LAST_VINTAGE} capex (${sum(vint.values()):,.0f}B; 2027+ assumed {growth}) "
             "must produce each year, $B.\n10% return; 65% servers (6 yrs), 35% buildings (25 yrs); AWS's 58.7% margin; "
             "each year's spending starts earning the next year.", fontsize=7.8, color=MUTED, va="top")
    fig.text(0.04, 0.03, CREDIT + " · " + SOURCES, fontsize=7, color=MUTED)
    fig.savefig(OUT / "multiyear-revenue-needed.png", facecolor="white")
    plt.close(fig)


def conclusion_chart() -> None:
    from breakeven import growth_needed, default_vintages, CURRENT_GROWTH
    rows = [
        ("Base case\n(10%, 6-yr servers, AWS margin)", growth_needed()[0]),
        ("8% required return", growth_needed(r=0.08)[0]),
        ("12% required return", growth_needed(r=0.12)[0]),
        ("Capex keeps growing 20% a year", growth_needed(default_vintages(growth=0.20))[0]),
        ("New revenue earns a 40% margin", growth_needed(margin=0.40)[0]),
        ("Chips obsolete in 3 years", growth_needed(server_life=3)[0]),
    ][::-1]
    fig, ax = plt.subplots(figsize=(8, 5.4), dpi=200)
    fig.subplots_adjust(left=0.37, right=0.95, top=0.72, bottom=0.16)
    vals = [v * 100 for _, v in rows]
    cols = [RED if v > CURRENT_GROWTH * 100 else BLUE for v in vals]
    bars = ax.barh([l for l, _ in rows], vals, color=cols, height=0.58)
    for b, v in zip(bars, vals):
        ax.text(v + 1, b.get_y() + b.get_height() / 2, f"{v:.0f}%", va="center", fontsize=10, fontweight="bold", color=INK)
    ax.axvline(CURRENT_GROWTH * 100, color=INK, lw=1.4, ls="--")
    ax.text(CURRENT_GROWTH * 100 - 0.8, len(rows) - 0.45, f"Actual growth, past year: {CURRENT_GROWTH:.0%}",
            fontsize=8.5, color=INK, va="bottom", ha="right")
    ax.set_xlim(0, 80)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="y", length=0, labelsize=9)
    ax.tick_params(axis="x", labelsize=8.5)
    fig.text(0.04, 0.95, "Is it worth it? Only if cloud revenue keeps\ngrowing at least ~31% a year through 2030",
             fontsize=14, fontweight="bold", va="top")
    fig.text(0.04, 0.82, "Lowest yearly growth in AWS + Google Cloud + Azure revenue that covers 2025–29 capex ($2.7T) at NPV = 0.\n"
             "Blue: below today's growth. Red: above it.", fontsize=8, color=MUTED, va="top")
    fig.text(0.04, 0.075, "Produced with AI (Claude) from our model. Back-of-the-envelope, not a forecast or investment advice.",
             fontsize=7, color=MUTED)
    fig.text(0.04, 0.04, CREDIT + " · " + SOURCES, fontsize=7, color=MUTED)
    fig.savefig(OUT / "conclusion-growth-needed.png", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    conclusion_chart()
    multiyear_chart()
    hero_wide()
    hero_portrait()
    heatmap()
    print("wrote", *sorted(p.name for p in OUT.glob("*.png")))
