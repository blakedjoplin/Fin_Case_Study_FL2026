"""Break-even cash flow for Big Tech's 2026 AI capex.

Question: what level annual after-tax cash flow, over the assets' useful
life, makes NPV = 0 on 2026 capex?  Then: how much new revenue is that?

    CF* = I * r / (1 - (1 + r) ** -n)        (same as Excel =PMT(r, n, -I))

Headline compares the three cloud providers' capex (Amazon, Alphabet,
Microsoft) with their own cloud revenue (AWS, Google Cloud, Azure). Meta is
shown separately because its AI payoff shows up in advertising, not cloud.

Run:  python model/breakeven.py
Inputs verified against company filings and call transcripts, as of Q3 2026
earnings (Oct 21-29, 2026). See resources/sources.md.
"""

# 2026 capex guidance, $B (midpoints). Definitions differ by company.
CAPEX_GUIDANCE_B = {
    "Amazon": 220.0,     # "approximately $220 billion" cash capex, Q3 2026 release (8-K Ex. 99.1)
    "Alphabet": 200.0,   # "$195-$205 billion", CFO on Q3 2026 call
    "Microsoft": 170.0,  # "approximately $170 billion" CALENDAR 2026, CFO on FY27 Q1 call
    "Meta": 140.0,       # "$135-145 billion" incl. finance lease principal, Q3 2026 release
}
CLOUD_CAPEX_B = sum(v for k, v in CAPEX_GUIDANCE_B.items() if k != "Meta")   # 590.0
META_CAPEX_B = CAPEX_GUIDANCE_B["Meta"]                                      # 140.0
CAPEX_B = sum(CAPEX_GUIDANCE_B.values())                                     # 730.0

# Q3 2026 cloud revenue, $B (quarter), from each company's release
CLOUD_REV_Q3_B = {"AWS": 45.984, "Google Cloud": 30.709, "Azure": 33.165}
CLOUD_RUN_RATE_B = 4 * sum(CLOUD_REV_Q3_B.values())   # ~439.4

# AWS Q3 2026 (Amazon 10-Q, segment note): operating income 17,773; D&A 9,230; sales 45,984 ($M)
AWS_EBITDA_MARGIN = (17_773 + 9_230) / 45_984          # ~0.587

TAX = 0.21               # US federal statutory rate
REQUIRED_RETURN = 0.10   # assumption (8-12% range shown)
SERVER_LIFE = 6          # Alphabet "generally ... six years"; Meta 5.5; Microsoft 2-6; Amazon 5-6
BUILDING_LIFE = 25       # assumption within Alphabet's 7-40 yr range for buildings
SERVER_SHARE = 0.65      # Alphabet CFO, Q3 2026 call: ~65% servers/networking, 35% data centers; Meta 10-K PP&E 64/36


def breakeven_cf(capex: float, r: float, n: float) -> float:
    """Level annual cash flow with NPV = 0 at required return r over n years."""
    return capex * r / (1 - (1 + r) ** -n)


def npv(capex: float, r: float, cf: float, n: int) -> float:
    return -capex + sum(cf / (1 + r) ** t for t in range(1, n + 1))


def blended_cf(capex: float, r: float, server_life: float = SERVER_LIFE,
               server_share: float = SERVER_SHARE,
               building_life: float = BUILDING_LIFE) -> float:
    """Servers and buildings depreciate on different lives; sum the two annuities."""
    return (breakeven_cf(capex * server_share, r, server_life)
            + breakeven_cf(capex * (1 - server_share), r, building_life))


def blended_dep(capex: float, server_life: float = SERVER_LIFE,
                server_share: float = SERVER_SHARE,
                building_life: float = BUILDING_LIFE) -> float:
    return capex * server_share / server_life + capex * (1 - server_share) / building_life


def revenue_needed(cf: float, dep: float, margin: float, tax: float = TAX) -> float:
    """Incremental revenue at an EBITDA margin that yields cf after tax.

    cf = (Rev * margin) * (1 - tax) + tax * D
    """
    return (cf - tax * dep) / (margin * (1 - tax))


def scenarios(capex: float = CLOUD_CAPEX_B, r: float = REQUIRED_RETURN) -> list[tuple[str, float, float]]:
    """(label, cash flow needed, revenue needed) for the headline scenarios."""
    cf_all = breakeven_cf(capex, r, SERVER_LIFE)
    dep_all = capex / SERVER_LIFE
    cf_bl = blended_cf(capex, r)
    dep_bl = blended_dep(capex)
    return [
        ("Blended lives, AWS margin", cf_bl, revenue_needed(cf_bl, dep_bl, AWS_EBITDA_MARGIN)),
        ("All 6-yr, AWS margin", cf_all, revenue_needed(cf_all, dep_all, AWS_EBITDA_MARGIN)),
        ("All 6-yr, 40% margin", cf_all, revenue_needed(cf_all, dep_all, 0.40)),
    ]


def main() -> None:
    print(f"Cloud providers' 2026 capex (Amazon + Alphabet + Microsoft): ${CLOUD_CAPEX_B:.0f}B")
    print(f"AWS + Google Cloud + Azure, Q3 2026 x 4: ${CLOUD_RUN_RATE_B:.1f}B")
    print(f"AWS EBITDA margin, Q3 2026: {AWS_EBITDA_MARGIN:.1%}\n")

    print("Break-even annual after-tax cash flow ($B/yr), cloud providers")
    lives = (3, 4, 5, 6, 25)
    print("rate  " + "  ".join(f"{n:>5}y" for n in lives))
    for r in (0.08, 0.10, 0.12):
        print(f"{r:>4.0%}  " + "  ".join(f"{breakeven_cf(CLOUD_CAPEX_B, r, n):6.1f}" for n in lives))

    print("\nHeadline scenarios (10% required return)")
    for label, cf, rev in scenarios():
        print(f"  {label:<28} cash flow ${cf:6.1f}B  revenue ${rev:6.1f}B  "
              f"= {rev / CLOUD_RUN_RATE_B:.0%} of today's three clouds")

    base = breakeven_cf(CLOUD_CAPEX_B, 0.10, 6)
    print(f"\nHand-check (BA II Plus N=6, I/Y=10, PV=-590, CPT PMT): {base:.1f}")
    print(f"NPV at that cash flow: {npv(CLOUD_CAPEX_B, 0.10, base, 6):.6f}")

    m_cf = blended_cf(META_CAPEX_B, 0.10)
    m_rev_lo = revenue_needed(m_cf, blended_dep(META_CAPEX_B), AWS_EBITDA_MARGIN)
    m_cf6 = breakeven_cf(META_CAPEX_B, 0.10, 6)
    m_rev_hi = revenue_needed(m_cf6, META_CAPEX_B / 6, 0.40)
    print(f"\nMeta separately (${META_CAPEX_B:.0f}B): ${m_rev_lo:.0f}-{m_rev_hi:.0f}B of new revenue per year")

    all_cf = breakeven_cf(CAPEX_B, 0.10, 6)
    print(f"\nAll four (${CAPEX_B:.0f}B), 10%, 6 yrs: ${all_cf:.1f}B/yr cash flow")

    vint = default_vintages()
    print(f"\nMore than one year: 2025 actual ${CAPEX_2025_B['total']:.1f}B, 2026 ${CLOUD_CAPEX_B:.0f}B guidance, "
          f"2027-{LAST_VINTAGE} assumed to grow {GROWTH_AFTER_2026:.0%}/yr")
    by_year = multi_year(vint)
    print("year  " + "  ".join(f"{v:>6}" for v in vint) + "    total  % of today")
    for y, parts in by_year.items():
        tot = sum(parts.values())
        print(f"{y}  " + "  ".join(f"{parts[v]:6.1f}" for v in vint) + f"  {tot:7.1f}  {tot / CLOUD_RUN_RATE_B:5.0%}")
    peak_y = max(by_year, key=lambda y: sum(by_year[y].values()))
    print(f"Peak: ${sum(by_year[peak_y].values()):.0f}B in {peak_y}  (total capex 2025-{LAST_VINTAGE}: ${sum(vint.values()):.0f}B)")


# ---- More than one year ---------------------------------------------------
# Calendar-2025 actual capex, $B
CAPEX_2025_B = {
    "Amazon": 131.819,   # purchases of property and equipment, FY2025 (Q4 2025 release cash flow statement)
    "Alphabet": 91.4,    # FY2025 10-K, MD&A: capital expenditures $91.4B
    "Microsoft": 118.0,  # CY2025 incl. finance leases, CFO on calls: 21.4 + 24.2 + 34.9 + 37.5
}
CAPEX_2025_B["total"] = sum(CAPEX_2025_B.values())   # ~341.2
FIRST_VINTAGE, LAST_VINTAGE = 2025, 2029    # five years of spending
GROWTH_AFTER_2026 = 0.0                      # assumption: no company has given 2027+ guidance


def default_vintages(last: int = LAST_VINTAGE, growth: float = GROWTH_AFTER_2026) -> dict:
    """2025 actual, 2026 guidance, then 2026 grown at `growth` per year through `last`."""
    v = {2025: CAPEX_2025_B["total"], 2026: CLOUD_CAPEX_B}
    for y in range(2027, last + 1):
        v[y] = CLOUD_CAPEX_B * (1 + growth) ** (y - 2026)
    return v


VINTAGES = tuple(default_vintages())


def vintage_revenue(capex: float, years_since: int, r: float = REQUIRED_RETURN,
                    server_life: float = SERVER_LIFE, server_share: float = SERVER_SHARE,
                    building_life: float = BUILDING_LIFE, margin: float = AWS_EBITDA_MARGIN) -> float:
    """Revenue a vintage must produce in its k-th year of service (k = 1, 2, ...)."""
    if years_since < 1 or capex <= 0:
        return 0.0
    srv, bld = capex * server_share, capex * (1 - server_share)
    cf = dep = 0.0
    if years_since <= server_life:
        cf += breakeven_cf(srv, r, server_life)
        dep += srv / server_life
    if years_since <= building_life:
        cf += breakeven_cf(bld, r, building_life)
        dep += bld / building_life
    return max(0.0, revenue_needed(cf, dep, margin)) if cf else 0.0


def multi_year(capex_by_vintage: dict | None = None, first: int = 2026, last: int = 2040, **kw) -> dict:
    """Revenue needed in each calendar year, by vintage. Each year's spending starts earning the next year."""
    capex_by_vintage = capex_by_vintage or default_vintages()
    return {y: {v: vintage_revenue(c, y - v, **kw) for v, c in capex_by_vintage.items()}
            for y in range(first, last + 1)}


# ---- Conclusion: is it worth it? -------------------------------------------
# Revenue the three clouds already earned before this build-out (2024):
BASE_2024_B = {
    "AWS": 107.6,          # Amazon Q4 2024 release: AWS segment sales $107.6B
    "Google Cloud": 43.3,  # Alphabet 2024 (as reported)
    "Azure": 75.0,         # Microsoft FY25 (Jul 2024-Jun 2025): "Azure surpassed $75 billion" - slightly high for CY2024
}
# Year-ago quarter (Q3 2025): AWS $33,006M (Amazon 10-Q), Google Cloud ~$15.2B (Alphabet), Azure $22,384M (Microsoft release)
CLOUD_REV_Q3_2025_B = {"AWS": 33.006, "Google Cloud": 15.2, "Azure": 22.384}
CURRENT_GROWTH = CLOUD_RUN_RATE_B / (4 * sum(CLOUD_REV_Q3_2025_B.values())) - 1     # ~55.6%


def growth_needed(vint: dict | None = None, **kw) -> tuple[float, int]:
    """Lowest constant annual growth in AWS+GC+Azure revenue (from today's run rate, 2026)
    that covers pre-2025 revenue plus the new revenue every vintage needs, in every year.
    Assumes revenue from pre-2025 data centers stays at its 2024 level."""
    base = sum(BASE_2024_B.values())
    need = {y: sum(p.values()) for y, p in multi_year(vint or default_vintages(), **kw).items()}
    rates = {y: ((base + need[y]) / CLOUD_RUN_RATE_B) ** (1 / (y - 2026)) - 1 for y in need if y > 2026}
    y = max(rates, key=rates.get)
    return rates[y], y


if __name__ == "__main__":
    main()
    g, y = growth_needed()
    print(f"\nWorth it? Base case needs AWS+GC+Azure to grow >= {g:.1%}/yr (binding year {y}); "
          f"they grew {CURRENT_GROWTH:.1%} over the past year.")
    for label, kw in [("40% margin", {"margin": 0.40}), ("chips last 3 yrs", {"server_life": 3}),
                      ("8% required return", {"r": 0.08}), ("12% required return", {"r": 0.12})]:
        print(f"  {label:<20} {growth_needed(**kw)[0]:.1%}")
    print(f"  {'capex +20%/yr':<20} {growth_needed(default_vintages(growth=0.20))[0]:.1%}")
