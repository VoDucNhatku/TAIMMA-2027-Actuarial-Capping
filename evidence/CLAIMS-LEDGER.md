# Claims Ledger: TAIMMA 2027 Manuscript

Updated: 2026-12-06  
Target Venue (`SCOPE-1`): **TAIMMA 2027** (Springer CCIS proceedings, Springer `llncs` format, 15 pages, single-blind review; firm deadline `2026-12-09 AoE` = `2026-12-10 18:59` UTC+7).

## Scope Constraints (`SCOPE-1` – `SCOPE-3`)

| ID | Binding Constraint | Authority |
|---|---|---|
| `SCOPE-1` | Single-submission conference track (`paper/main.pdf`, 15 pages `llncs`, single-blind, TAIMMA 2027; no parallel dual submission). | `paper/main.tex`; TAIMMA 2027 CfP |
| `SCOPE-2` | Public French motor portfolio `plos-0238000-motor.csv` (Su & Bai, 2020, `668,897` policies, `24,944` positive-claim policies, SHA-256 `1aefa1465b667555a9341dc8eca11328a448f585dbebc3a2c4dfab0f9b207941`). Prospective predictors only (`ClaimNb`, `ClaimSev`, `IDpol`, `Exposure` strictly excluded from features). Target `A = ClaimNb * ClaimSev` denotes **recorded policy loss**. | `experiment/capping_protocol.py`; `test_capping_protocol.py` |
| `SCOPE-3` | All quantitative claims require `4 x 5 = 20` rotating folds (`rep_seeds = [101, 202, 303, 404]`), Nadeau–Bengio (2003) paired overlap tests (`df = 19`, factor `1/20 + 0.2/0.6 = 0.3833`), Wilcoxon signed-rank checks, Holm multiplicity adjustment (`Holm-12`), Frees–Meyers–Cummings (2011, 2014) joint minimax evaluation, and leave-top-claims (`drop1`, `drop5`) audits. | `experiment/capping_protocol.py`; `experiment/verify_results.py` |

## Verified Claims

| ID | Status | Claim | Evidence Class | Source |
|---|---|---|---|---|
| `C-01` | `active` | **Top-rank invariance alongside asymmetric Tweedie sensitivity:** `FS-HGB` leads every cap (`OOF Gini 0.4494 -> 0.4512`, `OOF P10 1588.03 -> 1587.53`, joint minimax `0.0720`), whereas `TW15-HGB` improves at `c=50,000` across all `4` OOF reps (`+0.0097` Gini = `[+0.0130, +0.0089, +0.0069, +0.0101]`; `p_W = 7.08e-4`, `p_NB = 0.1455`; drop-1 `dP10 = -9.95`, `p_NB = 0.0204`; minimax `0.1776 -> 0.1399`) and `TW19-HGB` gains `+0.0147` OOF Gini (`p_W = 0.0023`, `p_NB = 0.1615`). | `OBSERVED` + `DERIVED` | `experiment/out-v2-20fold/{fold_results.csv,oof_results.csv,pairwise_tests.json,minimax_gini.json}` |
| `C-02` | `active` | **Cross-family thresholds and non-significant secondary swaps:** At `50k`, `TW15-HGB` (`+0.0190`, `p_NB = 0.0292`) and `TW19-HGB` (`+0.0207`, `p_NB = 0.0323`) fall below unadjusted `0.05` vs `FS-GLM`, yet Holm-12 stays `>= 0.1505` (`0.2625` for `TW15/TW19-HGB`). Secondary `TW15-GLM` vs `FS-GLM` (`p_NB = 0.9265`) and `TW19-HGB` vs `TW15-HGB` (`p_NB = 0.6605`) Gini swaps are non-significant and diverge from Poisson deviance. | `OBSERVED` + `DERIVED` | `experiment/out-v2-20fold/{oof_results.csv,pairwise_tests.json}` |
| `C-03` | `active` | **Calibration shortfalls, capped-target masking, and PAVA zero-floor pole:** Raw `50k` models average `0.7520` 20-fold bias (`-24.8%` shortfall; `0.6594` OOF for `TW19-HGB`), while `S_cap(raw)` `FS-HGB` averages `0.8397 -> 0.7678` uncapped bias. Dev balance `corr` yields `0.9969–1.0006` OOF balance without altering Gini, whereas `auto` PAVA drops fold Gini (`0.0037–0.0088`) and raises $D_{1.5}$ (`77.29–80.12 -> 91.41–299.75`) with `94.1%–110.0%` originating from left-tail zero-pooling (`<= 1.1e-6`) via the `4 y \mu^{-0.5}` pole. | `OBSERVED` + `DERIVED` | `experiment/out-v2-20fold/{fold_results.csv,oof_results.csv}`; `verify_manuscript_claims.py` |
| `C-04` | `active` | **Fold split variance vs OOF governance & `PP-HGB` collapse:** Single `20%` test folds keep `0.2611–0.2632` `corr` bias SD due to the `4,075,400.56` (`6.80%`) policy (`0.6232–0.7861` when in test vs `1.3008–1.5213` when in dev); 4-rep OOF cuts bias SD to `<= 0.0024`. Unregularized Fold-0 `PP-HGB` (`lr=0.10, l2=0`) collapses in `10` trees (`raw_bias = 2.7139`, `corr_gini = -0.0624`). | `OBSERVED` + `DERIVED` | `experiment/out-v2-20fold/pp_hgb_diag.csv`, `fold_results.csv` |
