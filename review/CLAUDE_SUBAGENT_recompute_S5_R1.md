# Claude subagent — independent recompute of the §5 gate (R1)
- Date: 2026-12-11 ~15:05 CET. Model: Claude (general-purpose subagent). Inputs: public package te-is-libfree-p2d-s5-neg-audit only (no author script imported/run; results/ and CLAIMS read only after own numbers). Ran on a compute host, ulimit -v 8 GB, CPUs 20-23. Code: review/audit.py, review/audit2.py.
- Did not see: model code (d0_run/d0_build) — seed finding diagnosed by the author afterwards from scripts/d0_run.py:191.

## Numbers (primary = primary_indep; DEV site_dup all 0)
| contrast | primary | all DEV | author |
|---|---|---|---|
| seqp B−A | −1.61 [−5.56, +1.31] | −0.76 [−4.55, +2.56] | −1.61 [−5.44, +1.26] |
| seqp B−F0.5 | −0.48 [−3.58, +2.18] | −0.46 [−3.29, +2.10] | −0.48 [−3.57, +2.24] |
| seqp F0.5−F0.25 | −0.32 [−2.00, +1.43] | 0.00 [−1.62, +1.82] | −0.32 [−1.94, +1.43] |
| tool B−A | +5.65 [+0.83, +11.19] | +5.34 [+0.78, +10.57] | +5.65 [+0.83, +11.18] |
| seqp−tool @B | +0.81 [−1.92, +3.45] | +0.76 [−1.85, +3.23] | +0.81 [−1.94, +3.45] |
| seqp−tool @A | +8.06 [+1.21, +15.83] | +6.87 [0.00, +14.29] | — |

## Items
1. Main differences — PASS (points identical, CIs within 0.15 pp).
2. Arms / disjointness — PASS: arm flags match definitions; A 3,190 ev / 214 cl; B adds 1,823 ev / 397 new cl (0 overlap with A) → 611 (2.86×); DEV 43 cl ∩ training = 0; ntrain/ktrain/nnew match. F ktrain 264/313/412 (+50/99/198 new cl), cluster-sampled per seed. WARN: nesting F0.125 ⊂ F0.25 ⊂ F0.5 not verifiable from the package. Note: 28/29 DEV species also occur in training (cluster-disjoint, not species-disjoint).
3. Slope / literal PREREG — PASS: per doubling of total clusters (log2 611/412 = 0.569) −0.85 [−6.19, +3.96]; of new clusters −0.48 [−3.58, +2.28]. GO no; CONTINUE no; STOP: 2 of 3 conditions (slope CI upper not < +1). Only a non-pre-registered whole-curve OLS slope (new clusters, −0.18 [−1.34, +0.93]) would satisfy STOP literally — sensitivity only. Author's "adjust" = judgement outside the literal rows; label it so.
4. Oracles — PASS: c2=1 & orcD2=0 never (orcD2 is a true ceiling); c2=1 & orcG2=0 occurs (6 events seqp A, 4 seqp B), so orcG2 is not a ceiling; oracles constant across jobs. Headroom seqp A 29/124 (IS110 17; E. faecium 15; IS982 4; IS5 4; IS3 2); seqp B 31.
5. Permutation — PASS: seqp B−A changes only 4 events (1 better, 3 worse) in 4 clusters; exact cluster sign-flip two-sided p = 0.625. WARN: tool B−A changes 9 events (8+, 1−) in 4 clusters; cluster sign-flip two-sided p = 0.125 (minimum attainable with 4 clusters), event-level p = 0.043 → the bootstrap CI excluding 0 overstates certainty; qualify claim 5.
6. Misc — PASS: 5,244 events unique; all 50 pred files cover exactly the 131 DEV events; c0 ≤ c2 ≤ c5. WARN (new): for A and B arms (both models) the 5 seeds are identical row for row except `sec` → "5 seeds" is effectively one run; CIs reflect DEV sampling only.

## Overall
Verdict unchanged: none of the three rows met literally; B−A negative with CI upper < +2 in all sets. Two WARNs (seeds inert; tool +5.6 pp rests on 4 clusters) do not affect the seqp verdict.
