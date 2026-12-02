# BA II Plus check (emulator)

Run Nov 30, 2026 on the web BA II Plus emulator at https://baiiplus.nuxt.dev (P/Y = 1, C/Y = 1, END mode).
Keys: `2ND CLR TVM`, then enter N, I/Y, PV, FV = 0, `CPT PMT`.

| Check | N | I/Y | PV ($B) | FV | Emulator PMT | Model |
|---|---|---|---|---|---|---|
| Headline: all $590B as 6-year assets | 6 | 10 | −590 | 0 | **135.47** | 135.47 |
| Base case, servers (65% of $590B) | 6 | 10 | −383.5 | 0 | **88.05** | 88.05 |
| Base case, buildings (35% of $590B) | 25 | 10 | −206.5 | 0 | **22.75** | 22.75 |
| Base case total (servers + buildings) | | | | | **110.80** | 110.8 |

Screenshots in this folder.

To redo this check after the inputs change, use the skill in `.claude/skills/ba-ii-plus-check/` (`python .claude/skills/ba-ii-plus-check/scripts/checks.py` prints the keystrokes and expected results).
