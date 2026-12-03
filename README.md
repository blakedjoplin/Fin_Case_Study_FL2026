# Fin_Case_Study_FL2026

Code and resources for a FIN 3010 (Saint Louis University) case-study project:
**What would AI data centers have to earn?** A break-even NPV look at the roughly
$590B Amazon, Alphabet and Microsoft plan to spend on capex in 2026 (Meta's $140B shown separately),
compared with AWS, Google Cloud and Azure revenue.

Project notes, logs and planning live in a separate Obsidian vault, not in this repo.

> **Disclaimer.** A back-of-the-envelope model done as a class project (FIN 3010, SLU), not a forecast or investment advice. Each year's capex is treated as a project that starts earning the following year; spending after 2026 is an assumption (flat by default) and the model covers 2025–2029 by default. Not all of this capex is for cloud (Amazon's includes its retail network). Companies define capex differently (cash vs. including finance leases; Microsoft's figures are calendar-year). The EBITDA margin is AWS's current average applied to new revenue; required return and building life are assumptions.

## Contents
| Path | What |
|---|---|
| `docs/index.html` | The website (GitHub Pages): break-even calculator, multi-year view, Excel export and the conclusion (produced with AI): https://blakedjoplin.github.io/Fin_Case_Study_FL2026/ |
| `docs/conclusion.html` | Redirect to the conclusion section of the main page (the conclusion is now part of `index.html`, at `#conclusion`) |
| `model/breakeven.py` | Break-even cash flow model with verified inputs: scenario tables, blended lives, NPV check, revenue needed |
| `docs/fin-case-model.xlsx` | Excel model with live formulas (change any blue input; everything recalculates). Built by `model/export_excel.py` |
| `model/export_excel.py` | Builds the Excel model from the same inputs as `breakeven.py` |
| `model/charts.py` | Renders the LinkedIn images in `assets/` (needs matplotlib) |
| `assets/ba-ii-plus-check/` | BA II Plus emulator screenshots confirming 135.47, 88.05 and 22.75 |
| `.claude/skills/ba-ii-plus-check/` | Claude skill to redo the BA II Plus check after inputs change: prints the keystrokes and expected PMTs from the model (`scripts/checks.py`), runs them on the emulator, records screenshots. Includes a BA II Plus–style TVM solver (`scripts/tvm.py`) |
| `assets/` | `multiyear-revenue-needed.png` (2025–29 stacked), `hero-revenue-needed.png` (wide), `hero-revenue-needed-portrait.png` (LinkedIn 1080×1350), `heatmap-life-vs-return.png`, `calculator-demo.gif` |
| `concepts/concepts-sketch.html` | Early sketches of the three deliverable concepts (open in a browser) |
| `resources/sources.md` | Public data sources used to verify every input |

## Run the model
```
python model/breakeven.py      # tables, multi-year, worth-it test
python model/charts.py         # re-render the PNG charts (needs matplotlib)
python model/export_excel.py   # rebuild docs/fin-case-model.xlsx (needs openpyxl)
```

## Excel export
- On the website, **Export my numbers to Excel** downloads your current scenario (assumptions, one-year result, multi-year table, worth-it test) as an .xlsx file, built in the browser with SheetJS.
- **Download the full Excel model** gets `docs/fin-case-model.xlsx`, where every number is a formula driven by the Inputs sheet.

## Updating the numbers
The site does not pull data live. Inputs are typed in from company releases, calls and filings (as of Q3 2026 earnings, Oct 2026). To update after new earnings: edit the inputs in `model/breakeven.py`, the matching constants in `docs/index.html` (company capex on the checkboxes, `CLOUD26`, `CAPEX25`, `RUN`, `BASE2024`, `CUR_GROWTH`) and the conclusion section of `docs/index.html`; then rerun the three scripts above and push.

A scheduled check runs on the 10th of February, May, August and November, after each earnings season. If the companies have reported newer numbers, it verifies them against the primary sources, updates every place above and opens a pull request for review. Nothing changes on the live site until the pull request is merged.

## Status
Capex guidance and cloud revenue verified against each company's own Q3 2026 earnings release or call transcript (Oct 21–29, 2026). AWS EBITDA margin from Amazon's Q3 2026 10-Q; server lives from each company's 10-K; server/building split from Alphabet's Q3 2026 call (65/35), cross-checked with Meta's 10-K. Required return and building life are labeled assumptions. This is a back-of-the-envelope model, not a forecast.
