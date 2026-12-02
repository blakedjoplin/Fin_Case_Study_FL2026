"""BA II Plus-style time value of money solver (END mode, P/Y = C/Y = 1).

Sign convention matches the calculator: cash paid out is negative.
    PV * (1+i)^N + PMT * ((1+i)^N - 1) / i + FV = 0

Examples:
    python tvm.py --n 6 --iy 10 --pv -590 --fv 0 --cpt pmt      # 135.47
    python tvm.py --n 25 --iy 10 --pmt 22.75 --fv 0 --cpt pv    # -206.50
"""
import argparse


def _f(n, iy, pv, pmt, fv):
    i = iy / 100
    g = (1 + i) ** n
    ann = n if i == 0 else (g - 1) / i
    return pv * g + pmt * ann + fv


def solve(cpt, n=None, iy=None, pv=None, pmt=None, fv=0.0):
    v = dict(n=n, iy=iy, pv=pv, pmt=pmt, fv=fv)
    if cpt in ("pmt", "pv", "fv"):          # linear in these: solve directly
        v[cpt] = 0.0
        base = _f(**v)
        v[cpt] = 1.0
        slope = _f(**v) - base
        return -base / slope
    lo, hi = (1e-9, 1000.0)                 # n or iy: bisection
    v[cpt] = lo
    f_lo = _f(**v)
    for _ in range(200):
        mid = (lo + hi) / 2
        v[cpt] = mid
        f_mid = _f(**v)
        if (f_mid > 0) == (f_lo > 0):
            lo, f_lo = mid, f_mid
        else:
            hi = mid
    return (lo + hi) / 2


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("n", "iy", "pv", "pmt", "fv"):
        ap.add_argument(f"--{k}", type=float)
    ap.add_argument("--cpt", required=True, choices=["n", "iy", "pv", "pmt", "fv"])
    a = ap.parse_args()
    args = {k: getattr(a, k) for k in ("n", "iy", "pv", "pmt", "fv")}
    if args["fv"] is None:
        args["fv"] = 0.0
    print(f"{a.cpt.upper()} = {solve(a.cpt, **args):.2f}")
