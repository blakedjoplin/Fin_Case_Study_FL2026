"""Print the BA II Plus checks for the model's current inputs.

Run from the repo root:  python .claude/skills/ba-ii-plus-check/scripts/checks.py [--json]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "model"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import breakeven as m  # noqa: E402
from tvm import solve  # noqa: E402

I, r = m.CLOUD_CAPEX_B, m.REQUIRED_RETURN * 100
srv, bld = I * m.SERVER_SHARE, I * (1 - m.SERVER_SHARE)
checks = [
    ("Headline: all 2026 capex as server-life assets", m.SERVER_LIFE, I),
    ("Base case, servers", m.SERVER_LIFE, srv),
    ("Base case, buildings", m.BUILDING_LIFE, bld),
]
rows = []
for label, n, pv in checks:
    pmt = solve("pmt", n=n, iy=r, pv=-pv, fv=0)
    assert abs(pmt - m.breakeven_cf(pv, m.REQUIRED_RETURN, n)) < 1e-9
    rows.append({"check": label, "N": n, "I/Y": r, "PV": round(-pv, 4), "FV": 0, "PMT": round(pmt, 2),
                 "keys": f"2ND FV (CLR TVM) | {n:g} N | {r:g} I/Y | {pv:g} +|- PV | 0 FV | CPT PMT"})
total = round(rows[1]["PMT"] + rows[2]["PMT"], 2)

if "--json" in sys.argv:
    print(json.dumps({"checks": rows, "base_case_total": total}, indent=2))
else:
    for row in rows:
        print(f"{row['check']}\n  N={row['N']:g}  I/Y={row['I/Y']:g}  PV={row['PV']:g}  FV=0  ->  PMT {row['PMT']:.2f}\n  keys: {row['keys']}\n")
    print(f"Base case total (servers + buildings): {total:.2f}")
