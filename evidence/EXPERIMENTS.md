# Experiment Verification Log (`out-v2-20fold`)

Date: 2026-12-06  
Dataset: `plos-0238000-motor.csv` (`668,897` policies, `24,944` positive-claim contracts, total recorded loss `59,909,759.83`, SHA-256 `1aefa1465b667555a9341dc8eca11328a448f585dbebc3a2c4dfab0f9b207941`).

## Executed Verification Gates

1. **G1 Unit Contract (`experiment/test_capping_protocol.py`):** `7/7` tests PASS (`test_no_leakage_columns_in_features`, `test_rotating_splits_disjoint_and_exhaustive`, `test_lorenz_gini_scale_invariance_and_rate_ordering`, `test_lorenz_gini_tie_grouping_and_row_permutation_invariance`, `test_two_way_gini_properties`, `test_nadeau_bengio_analytic`, `test_holm_adjustment`).
2. **G2 Output Integrity (`experiment/verify_results.py`):** `13/13` forged semantic mutations rejected (`M1_bad_sha`, `M2_missing_fold`, `M3_corr_gini_drift`, `M4_nan_deviance`, `M5_bad_oof_count`, `M6_forged_oof_gini`, `M7_empty_minimax`, `M8_truncated_oof_rows`, `M9_missing_oof_cap`, `M10_flat_oof_gini`, `M11_missing_nested_keys`, `M12_duplicate_oof_swap`, `M13_invalid_pairwise_pval`); `VERIFY PASS: experiment/out-v2-20fold (smoke=False, rows=2880)`.
3. **Manuscript Claim Auditor (`experiment/verify_manuscript_claims.py`):** `5/5` forged text/citation mutations rejected; `100%` of Tables 1–4, inline statistics, and `17/17` bibliography entries match disk artifacts cleanly.
4. **PDF Layout & Citation Check:** `paper/main.pdf` = `15` pages (`fill_per_page[-1] = 0.79`), `0` Overfull `\hbox`, `findings: []`, `17/17` cited references matched with `0` orphan or missing keys.

## Summary of Full-Portfolio 4-Repetition OOF Metrics (`S_unc`, `corr`) [`OBSERVED`]

| Cap | Family | OOF Gini (SD) | OOF $D_{\mathrm{P10}}$ | OOF Gini Drop-1 | OOF $D_{\mathrm{P10}}$ Drop-1 | Joint $G_{\max}$ |
|---|---|---:|---:|---:|---:|---:|
| `inf` | `FS_GLM` | `0.4207 (0.0079)` | `1640.00` | `0.3818` | `1422.18` | `0.2701` |
| `inf` | `TW15_GLM` | `0.4116 (0.0118)` | `1633.60` | `0.3706` | `1429.26` | `0.2264` |
| `inf` | `TW19_GLM` | `0.4122 (0.0082)` | `1644.33` | `0.3720` | `1435.06` | `0.2468` |
| `inf` | `FS_HGB` | **0.4494** `(0.0067)` | **1588.03** | **0.4115** | **1379.02** | **0.0720** |
| `inf` | `TW15_HGB` | `0.4349 (0.0034)` | `1612.46` | `0.3952` | `1404.65` | `0.1776` |
| `inf` | `TW19_HGB` | `0.4314 (0.0060)` | `1625.44` | `0.3920` | `1413.74` | `0.2164` |
| `50000` | `FS_GLM` | `0.4221 (0.0065)` | `1643.83` | `0.3860` | `1419.46` | `0.2764` |
| `50000` | `TW15_GLM` | `0.4243 (0.0056)` | `1641.19` | `0.3871` | `1421.38` | `0.2794` |
| `50000` | `TW19_GLM` | `0.4158 (0.0068)` | `1655.03` | `0.3795` | `1433.04` | `0.2947` |
| `50000` | `FS_HGB` | **0.4512** `(0.0068)` | **1587.53** | **0.4131** | **1377.75** | **0.0859** |
| `50000` | `TW15_HGB` | `0.4446 (0.0058)` | `1602.33` | `0.4059` | `1393.43` | `0.1399` |
| `50000` | `TW19_HGB` | `0.4461 (0.0030)` | `1612.63` | `0.4070` | `1402.64` | `0.1811` |

## Constant Dev-Mean & Fold-0 `PP-HGB` Diagnostics [`OBSERVED`]

- Scalar-calibrated constant baseline (`constant_dev_mean_oof_check`): OOF bias `0.99995–1.00036` (`SD = 0.00017`), Poisson deviance `1770.3–1780.0`.
- Fold-0 `PP-HGB` (`pp_hgb_diag.csv`): `inf, lr=0.10, l2=0.0` stops at `10` trees (`raw_bias = 2.7139`, `corr_gini = -0.0624`, `corr_dev_p10 = 3258.97`); `inf, lr=0.05, l2=0.0` runs `75` trees (`0.5354`, `2480.72`); `200000, lr=0.10, l2=0.0` runs `27` trees (`0.5279`, `2476.60`).
