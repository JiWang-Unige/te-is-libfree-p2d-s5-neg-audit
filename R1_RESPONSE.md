# Round 1 → round 2: how each review item was handled (author's account — verify)
Round-1 reviews (independent): review/CHATGPT_review_S5_R1.md (FAIL on the decision label only), review/AISTUDIO_review_S5_R1.md (PASS-with-WARN; could not read the full events table or 46/50 prediction files), review/CLAUDE_SUBAGENT_recompute_S5_R1.md (numbers reproduced; 2 WARNs).

| # | Item | Source | Action | Result |
|---|---|---|---|---|
| 1 | None of the three registered rows is met → formal outcome must be INCONCLUSIVE, not STOP/adjust | ChatGPT (FAIL), subagent | adopted | formal outcome = INCONCLUSIVE / no registered row met |
| 2 | Record PAUSE/adjust separately as a post-result resource decision | ChatGPT | adopted | see "Verdict" |
| 3 | STOP row uses 或 (OR) so STOP is literally met | AI Studio | rejected | factual error: PREREG_section5.md L6 reads 且 (AND) |
| 4 | Slope denominator ambiguity (new vs total clusters) | all three | adopted | new clusters −0.48 [−3.6, +2.2]; total clusters −0.85 [−6.3, +3.9]; STOP slope condition fails under both; whole-curve OLS (new) −0.18 [−1.34, +0.93] is sensitivity only, not registered |
| 5 | A/B seeds are not independent fits (parity OOF split; fixed LightGBM seed) | ChatGPT, subagent; AI Studio saw identical hashes | disclosed | point estimates unchanged; CIs reflect DEV sampling only; described as "5 scheduled seeds, A/B deterministic" |
| 6 | F arms not nested | all three | disclosed | B − F0.5 still valid (F0.5 ⊂ B) |
| 7 | Completeness assertions | ChatGPT M4, AI Studio | adopted | scripts/d5_check.py (frozen d5_run.py unchanged); passes: 50 jobs, each pred file = the 131 DEV events, DEV clusters disjoint from all training and all non-DEV events, arm counts 3,190/214 and +1,823/397 |
| 8 | Export the real stage-2 oracle (orcS2) and split the recoverable errors | ChatGPT S1, AI Studio G(i) | done | results/diag/: frozen model code rerun at seed 0 for seqp/tool × A/B (c2 identical to the gate run). Primary seqp A, 50 errors = no correct dense candidate 21 (IS3 14) + dropped by stage-1 top-5 pruning 20 (IS110 14; E. faecium 13) + stage-2 ranking 9. orcS2 0.669, identical in A and B. errdecomp_seqp_A_primary.tsv has the per-event categories |
| 9 | seqp × data interaction | ChatGPT S6 | done | (seqpB − seqpA) − (toolB − toolA) = −7.26 pp [−14.6, −0.9] (10k cluster bootstrap) |
| 10 | Species / family influence | ChatGPT S7 | done | leave-one-species-out seqp B − A from −2.6 to −0.8 pp; leave-one-family-out −2.8 to −0.8; never > 0. seqp B − A rests on 4 changed events (4 clusters) |
| 11 | tool +5.6 pp rests on 4 clusters (cluster sign-flip p = 0.125) | subagent | wording qualified | |
| 12 | "tool" model is not sequence-free (stage-2 TSD/TIR features) | ChatGPT F3 | adopted | "tool + conventional TSD/TIR features" |
| 13 | Matching is boundary-error-blind, reference-locus-conditioned, not end-to-end | ChatGPT F2 | adopted (terminology) | |
| 14 | Resumed tool outputs not checksum-validated | ChatGPT F4/S5 | partly done | digIS rerun on one of the 5 rerun genomes: identical coordinates/strands; only multi-family label order and row ids differ (build uses coordinates only). ISEScan not separately rechecked |
| 15 | d5_run swallows worker errors; chain not fail-closed | ChatGPT | recorded as limitation | #7 shows all 50 outputs present |
| 16 | primary_indep = primary here (no site_dup in DEV) | ChatGPT, subagent | adopted | not presented as separate evidence |
| 17 | D0 GO and the 5,476-event resource are outside this audit | ChatGPT, AI Studio | wording | "outside the scope of the §5 decision (PREREG §5 reports resource value separately)" |
| 18 | Larger DEV (~125–130 primary clusters) could resolve the formal gate | ChatGPT G1 | not now | not worth compute just to turn INCONCLUSIVE into a formal STOP |

## Verdict after round 1 (to be checked)
- Formal gate outcome: **INCONCLUSIVE — no PREREG §5 row met.** seqp B − A −1.6 pp [−5.4, +1.3]; STOP has 2 of 3 conditions (2.86× clusters; CI upper < +2); the end-slope CI upper is > +1 under both definitions.
- Operational decision (post-result, recorded separately): **pause / adjust** — do not scale the same kind of training data to 50k; work on the failing groups instead: stage-1 end ranking (top-5 pruning loses 20 events, mostly IS110 in E. faecium) and candidate coverage (IS3: 14 events without any correct dense candidate). No new candidate generator is built here; coordinated with a sibling direction.
- Retracted: "ranker saturated", "more data cannot help by mechanism", "tool model has no sequence features", "falls in the STOP/adjust row".

## Round 2 outcome
- ChatGPT R2: PASS-with-WARN, no new verdict-changing error (review/CHATGPT_review_S5_R2.md). Wording fixes applied: aggregate orcS2 is 83/124 in both A and B, but 4 IS110 events change status (2 lost, 2 gained); stage-1 pruning failures = 20 overall, 14 IS110, 13 E. faecium, joint 13; diagnostics are restricted to primary DEV, seqp A, strict ≤ 2 bp. scripts/d5_check.py now also asserts the expected job grid, unique event ids and arm counts against meta.tsv (passes).
- U000 sensitivity (U000 removed from training): seqp B − A 0.0 [−3.4, +3.3]; tool B − A +3.2 [−1.0, +6.8]. Formal outcome unchanged (INCONCLUSIVE); the tool-model gain is not robust.
- AI Studio R2: not completed (technical failures; review/AISTUDIO_review_S5_R2.md).
- Final: formal outcome INCONCLUSIVE; operational decision pause/adjust. Audit closed.
