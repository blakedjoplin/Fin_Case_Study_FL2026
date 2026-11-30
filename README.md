# Fin_Case_Study_FL2026

Code and resources for a FIN 3010 (Saint Louis University) case-study project:
**What would AI data centers have to earn?** A break-even NPV look at the roughly
$590B Amazon, Alphabet and Microsoft plan to spend on capex in 2026 (Meta's $140B shown separately),
compared with AWS, Google Cloud and Azure revenue.

Project notes, logs and planning live in a separate Obsidian vault, not in this repo.

> **Disclaimer.** A back-of-the-envelope model built in a week for a finance class, not a forecast or investment advice. Each year's capex is treated as a project that starts earning the following year; spending after 2026 is an assumption (flat by default) and the model covers 2025–2029 by default. Not all of this capex is for cloud (Amazon's includes its retail network). Companies define capex differently (cash vs. including finance leases; Microsoft's figures are calendar-year). The EBITDA margin is AWS's current average applied to new revenue; required return and building life are assumptions.

## Contents
| Path | What |
|---|---|
| `docs/index.html` | Public break-even calculator (GitHub Pages): https://blakedjoplin.github.io/Fin_Case_Study_FL2026/ |
| `docs/conclusion.html` | Conclusion: is it worth it? (produced with AI): https://blakedjoplin.github.io/Fin_Case_Study_FL2026/conclusion.html |
| `model/breakeven.py` | Break-even cash flow model with verified inputs: scenario tables, blended lives, NPV check, revenue needed |
| `model/charts.py` | Renders the LinkedIn images in `assets/` (needs matplotlib) |
| `assets/ba-ii-plus-check/` | BA II Plus emulator screenshots confirming 135.47, 88.05 and 22.75 |
| `assets/` | `multiyear-revenue-needed.png` (2025–29 stacked), `hero-revenue-needed.png` (wide), `hero-revenue-needed-portrait.png` (LinkedIn 1080×1350), `heatmap-life-vs-return.png`, `calculator-demo.gif` |
| `concepts/concepts-sketch.html` | Early sketches of the three deliverable concepts (open in a browser) |
| `resources/sources.md` | Public data sources used to verify every input |

## Run the model
```
python model/breakeven.py
```
No dependencies beyond Python 3.

## Status
Capex guidance and cloud revenue verified against each company's own Q3 2026 earnings release or call transcript (Oct 21–29, 2026). AWS EBITDA margin from Amazon's Q3 2026 10-Q; server lives from each company's 10-K; server/building split from Alphabet's Q3 2026 call (65/35), cross-checked with Meta's 10-K. Required return and building life are labeled assumptions. This is a back-of-the-envelope model, not a forecast.
