# Author's reading (claims to verify)
1. seqp, primary: B − A = −1.6 pp [−5.4, +1.3] (c2); end-of-curve B − F0.5 = −0.5 pp [−3.6, +2.2]. Same direction in primary_indep and all_dev.
2. Against PREREG §5 none of the three rows is met literally: GO and CONTINUE fail (point estimate < +2, slope < +1); STOP needs training clusters ≥ 2× D-P1 (611 vs 214: met), CI upper < +2 (met), and end-slope CI upper < +1 (not met: +2.2).
3. Author's verdict: "STOP / adjust" row, adjust part — do not scale the same kind of training data further (to 50k); instead analyse and fix the failing groups. The wording is limited to "stop scaling the same kind of training data".
4. orcG2 is NOT a ceiling for seqp (stage 2 re-ranks a dense candidate set); the relevant ceiling is orcD2 = 0.831. seqp A leaves 29 primary events (≈ 23 pp) below orcD2; 17 of them are IS110 (15 from Enterococcus faecium). An earlier internal note claimed the ranker was saturated at orcG2; the author retracted it.
5. The tool-only model does gain: tool B − A = +5.6 pp [+0.8, +11.2]; seqp − tool on B = +0.8 pp [−1.9, +3.4].
6. DEV is small: 124 primary events in 38 clusters; CIs are wide.
