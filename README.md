# P2-D §5 scale-up gate — negative-result audit package

Paper 2 studies library-free boundary annotation of bacterial insertion sequences (IS). Direction P2-D asked whether
adding a larger, independently mined training set (D-NEW-TRAIN) improves exact-boundary accuracy of a two-stage
learning-to-rank boundary model on a held-out development set (D-NEW-DEV). This repository holds everything needed
to audit the **gate decision**. It does not hold the model code (unpublished; reviewed separately in a private repo),
genome coordinates, boundary truth, or the sealed test-set manifests (not used by this gate).

## Layout
| Path | What |
|---|---|
| `PREREG_section5.md` | The pre-registered gate (§5, frozen before D-NEW existed; Chinese). GO / CONTINUE / STOP rows. |
| `scripts/d5_run.py` | The gate script. Modes `comb` and `run` need the private model code; mode `eval` runs from this repo alone. |
| `data/comb/events.tsv` | One row per event: id, source (D-P1 sources `p1_*`, `D-NEW-TRAIN`, `D-NEW-DEV`), family, species, element cluster (`elem_cl_v1`, bootstrap unit), resolution flags, `disputed`, `ncall` (number of tool calls), `main_train`, `site_dup`, `tier`, and derived arm flags `arm_A_train`, `arm_B_extra_train`, `test_DEV`. |
| `preds/jobs.tsv`, `preds/pred_<model>_<cfg>_s<seed>.tsv` | Per-DEV-event outcome of each of 50 jobs (model seqp / tool × cfg A, B, F0.125, F0.25, F0.5 × seeds 0–4). Predicted coordinates removed; columns c0/c2/c5 (chosen pair within 0/2/5 bp at both ends of the ambiguity-aware strict truth set), cL* (length-only variant), orcD2 (any dense candidate pair within 2 bp), orcG2 (any exact tool-proposed pair within 2 bp), ntrain, ktrain (training clusters), nnew, sec. |
| `results/gates.tsv`, `summary.tsv`, `meta.tsv` | Outputs of `d5_run.py ... eval`. |
| `results/oracle_by_cfg.tsv`, `oracle_by_family_primary.tsv` | Oracle tables (author-computed from `preds/`). |
| `R1_RESPONSE.md`, `results/diag/`, `data/dev_events.tsv`, `scripts/d5_check.py`, `review/` | Round 2: handling of round-1 reviews, stage-2 oracle diagnostics, DEV-only event table, completeness check, round-1 review records. |
| `CLAIMS_TO_VERIFY.md` | The author's reading — **claims to verify, not facts**. |
| `MANIFEST.tsv` | sha256 and line counts. |

## Reproduce the gate table
```
mkdir out && cp preds/* out/ && cp -r data/comb out/
python scripts/d5_run.py x x x out eval      # first three args unused in eval mode
diff out/gates.tsv results/gates.tsv
```
(pandas, numpy; 10k cluster-bootstrap, seed 20261210. The author's rerun from this package reproduced gates.tsv with max abs difference 0.0.)

## Conventions to verify
- Primary set = DEV events with both ends resolved (`resL`, `resR` ≠ `unresolved`); `primary_indep` also drops `site_dup == 1`.
- Metric c2 is the pre-registered "R-seq+" metric; model `seqp` is the primary model; `tool` is a model using tool-call features only.
- Bootstrap unit = `elem_cl_v1` element cluster; per-seed predictions are averaged per event before bootstrapping.
- Arm A trains on D-P1 events with `disputed == 0` and `ncall > 0`; arm B adds D-NEW-TRAIN events with `main_train == 1` and `ncall > 0`; F arms add a random fraction of D-NEW-TRAIN clusters (seeded by seed and fraction).
- DEV clusters are disjoint from all training clusters by construction (check it).
