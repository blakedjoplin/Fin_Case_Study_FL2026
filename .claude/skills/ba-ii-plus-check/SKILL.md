---
name: ba-ii-plus-check
description: Hand-check the break-even annuities on a BA II Plus emulator (baiiplus.nuxt.dev) and record the result. Use after the model inputs change, or when asked to verify a PMT, PV, N or I/Y figure "on a financial calculator" or "BA II Plus".
---

# BA II Plus check

The model's core number is a loan-style annuity: the level yearly cash flow that makes NPV = 0,
`C = I × r / (1 − (1 + r)^−n)`, which is the BA II Plus `CPT PMT` result. This skill
re-checks those numbers on a BA II Plus emulator, the way a finance student would by hand, and
records the result with screenshots.

## 1. Get the checks to run

From the repo root:

```bash
python .claude/skills/ba-ii-plus-check/scripts/checks.py
```

It reads the current inputs from `model/breakeven.py` and prints, for each check, the key
sequence and the PMT the model expects:

- **Headline:** all 2026 capex as 6-year assets (`N=6, I/Y=10, PV=−590` → 135.47 with October 2026 inputs).
- **Servers:** the server share of 2026 capex over the server life.
- **Buildings:** the building share over the building life.
- **Base case total:** servers + buildings.

`checks.py --json` gives the same as JSON. `scripts/tvm.py` is a small BA II Plus–style TVM solver
(same sign convention) for any other figure: `python .../tvm.py --n 6 --iy 10 --pv -590 --fv 0 --cpt pmt`.
It reproduces the math only; the emulator is the independent check.

## 2. Run them on the emulator

Open https://baiiplus.nuxt.dev in a browser (the built-in browser or Claude in Chrome; this site
has no API). Click the on-screen keys:

1. **Settings, once:** `2ND` `I/Y` (P/Y) → `1` `ENTER`, `↓` (C/Y) shows 1, then `2ND` `CPT` (QUIT).
   Check END mode: if the screen shows `BGN`, press `2ND` `PMT` (BGN), `2ND` `ENTER` (SET), `2ND` `CPT`.
2. **Before each check:** `2ND` `FV` (CLR TVM).
3. **Enter each value, then its key:** `6` `N` · `10` `I/Y` · `590` `+|-` `PV` · `0` `FV`.
   Negative numbers: type the number, then `+|-`, then the TVM key.
4. **Compute:** `CPT` `PMT`. Read the display (shown positive, e.g. `PMT= 135.47`).
5. Take a screenshot of the display after each `CPT PMT`.

A check passes when the emulator's PMT matches the model to the cent (±0.01).

## 3. Record it

- Save screenshots to `assets/ba-ii-plus-check/` with numbered names (e.g. `1-headline-590B-6yr.png`).
- Update the table in `assets/ba-ii-plus-check/README.md`: date, N, I/Y, PV, FV, emulator PMT, model value.
- If the inputs changed, update the BA II Plus sentences in `docs/index.html` ("How it works" section)
  with the new keystrokes and results, and the date in "(October 2026 inputs)".
- If anything doesn't match, stop and report both numbers; don't change the model to fit.
