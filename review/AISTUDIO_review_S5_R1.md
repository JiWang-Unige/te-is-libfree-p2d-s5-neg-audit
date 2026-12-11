# Google AI Studio — §5 gate stage-audit, round 1 (faithful excerpt)
- Date: 2026-12-11 14:42–14:52 CET (first run "An internal error has occurred"; retried with a follow-up in the same chat). URL: https://aistudio.google.com/prompts/1KZaCTtIvOPaCmdQNCo4xr5Oe1xXAsT7H . Model Gemini 4 Hydrogen, Thinking Extra High, URL context + Grounding with Google Search on. Prompt: discussion/PROMPT_stage_audit_S5_AIStudio_EN.txt. Public repo only; D0 model code not provided (not uploaded, per user rule "不要上传文件").
- **Not read**: data/comb/events.tsv truncated at ~280 lines (no D-NEW-TRAIN / D-NEW-DEV rows seen); 46 of 50 pred files (tool rejects URLs not listed verbatim); private d0_run.py. Item F explicitly not audited and not counted as passed.
- Overall: **PASS-with-WARN**.

## Items
- A Integrity — WARN: eval outputs reproduce from the 4 readable pred files by hand tally (all_dev seqp A 77/131, B 76/131, tool A 68/131, orcD2 108/131, orcG2 78/131). oracle_*.tsv lack a generating script in the repo. MANIFEST shows identical sha256 across tool seeds (tool_A s1/s2/s4; tool_B s0/s1/s3/s4) — seed handling not checkable.
- B Arms — WARN: filters as described; F arms not nested (seed depends on fraction); ktrain = 214 + round(f·397) identical across seeds and models; DEV cluster disjointness not verifiable from the truncated events.tsv and no assertion in d5_run.py.
- C Statistics — PASS (seed averaging, cluster bootstrap, paired join, percentile CI, filters).
- D Gate — WARN: claims the STOP row uses 或 ("OR") so STOP is literally met. **Factually wrong**: the frozen text (PREREG.md L130, PREREG_section5.md L6, frozen 2026-12-09) reads "…CI 上界 < +2 pp **且** 末段斜率 CI 上界 < +1 pp / 倍增" (AND). Total-cluster normalisation −0.851 pp/doubling [−6.28, +3.94]; F0.25→B −0.84 pp/doubling.
- E Oracles — WARN: orcG2 not a ceiling (6 events c2=1 & orcG2=0 listed); orcD2 is the dense-table ceiling, stage-1 vs stage-2 split unverifiable; 29 / 17 IS110 confirmed; 15 E. faecium unverified (truncation).
- F — N/A (not audited, not passed).
- G: a larger DEV from the same distribution would likely tighten rather than flip B−A; needed before ruling out all scaling or designing a fix: (i) decompose the 29-event gap into stage-1 pruning vs stage-2 ranking; (ii) audit D-NEW-TRAIN vs D-P1 family/label-resolution shifts to explain tool +5.6 vs seqp −1.6.
- H Wording — WARN: "stop scaling the same kind of training data" supported; "D0 GO and the 5,476-event resource are unaffected" outside this audit's scope — qualify as such.
