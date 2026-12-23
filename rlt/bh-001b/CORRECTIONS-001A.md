# Corrections to RLT-BH-001A

The sealed folder `rlt/bh-001a/` is unchanged. Corrections live here.

| Id | 001A item | Defect | Correction in 001B |
|---|---|---|---|
| K1 | `accept.py`, axiom audit of the 20 upstream theorems | The pattern collected only names it already knew. A theorem resting on `axiom hidden : False` would have passed. | Every name in every axiom list is parsed and compared with a registered set for that theorem. The kernel export is scanned separately for axiom declarations. |
| K2 | `accept.py`, check of the 8 RLT Lean statements | Same weakness: it searched for `sorry` and `ofReduceBool` only. | Same audit. |
| K3 | `accept.py`, check A5 | It passed whenever the upper confidence limit was above 0. That shows "advantage not demonstrated", which is weaker than the reported "no advantage". | Three-way rule with a margin: see `REGISTRATION.md`, A5. |
| K4 | `FINDINGS.md`, A5 row: "YB slightly worse" | Supported at 0.01 and 0.03 rad. At 0.1 rad the interval includes 0. | Restated from fresh seeds in the 001B report. |
| K5 | `FINDINGS.md`, F4: the effect "reverses for iSWAP" | It compared one axis-aligned gate with 50 random variants. Exploration for 001B found that rotated copies of iSWAP, which also satisfy the YBE, behave differently from that one gate. | Tested as H6 with a population of gates on both sides. |

K1–K3 were raised by Dan Hawkley's review. K4 and K5 were found while preparing 001B.

One defect in 001B's own runner was found and fixed during development: Nanoda reports success on an export with
0 declarations, and the first version of the check accepted that. The runner now requires every registered theorem in
the export and compares the number of checked declarations. An empty export is kept as a permanent control.
