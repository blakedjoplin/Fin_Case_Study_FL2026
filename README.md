# Fin_Case_Study_FL2026

Code and resources for a FIN 3010 (Saint Louis University) case-study project:
**What would AI data centers have to earn?** A break-even NPV look at the roughly
$730B that Amazon, Alphabet, Meta and Microsoft plan to spend on capex in 2026.

Project notes, logs and planning live in a separate Obsidian vault, not in this repo.

## Contents
| Path | What |
|---|---|
| `docs/index.html` | Public break-even calculator (GitHub Pages): https://blakedjoplin.github.io/Fin_Case_Study_FL2026/ |
| `model/breakeven.py` | Break-even cash flow model with verified inputs: scenario tables, blended lives, NPV check, revenue needed |
| `model/charts.py` | Renders the LinkedIn images in `assets/` (needs matplotlib) |
| `assets/` | `hero-revenue-needed.png`, `heatmap-life-vs-return.png` |
| `concepts/concepts-sketch.html` | Early sketches of the three deliverable concepts (open in a browser) |
| `resources/sources.md` | Public data sources used to verify every input |

## Run the model
```
python model/breakeven.py
```
No dependencies beyond Python 3.

## Status
Capex guidance and cloud revenue verified against each company's own Q3 2026 earnings release or call transcript (Oct 21–29, 2026). Server share, margin and required return are labeled assumptions. This is a back-of-the-envelope model, not a forecast.
