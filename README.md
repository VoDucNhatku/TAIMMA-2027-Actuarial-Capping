# When Policy-Total Loss Capping Meets Actuarial Model Selection (TAIMMA 2027)

Official artifact repository for the **TAIMMA 2027** (*First International Conference on Transformative Applied Informatics and Mixed-Methods Analytics*, Springer CCIS `llncs` full paper, 15 pages):

> **When Policy-Total Loss Capping Meets Actuarial Model Selection: Asymmetric Tail Influence, Calibration Breakdown, and Out-of-Fold Validation**
> Gia Bao Duong, Loi Kieu Nhi Tran, Duc Nhat Vo, Nguyen Minh Hai Tran (FPT University, Ho Chi Minh Campus, Viet Nam)
>
> **Vietnamese reading edition:** [TAIMMA2027_Ban_Tieng_Viet.pdf](TAIMMA2027_Ban_Tieng_Viet.pdf) (`17` pages, with 22-term Glossary) · [BAN-DICH-TIENG-VIET.md](BAN-DICH-TIENG-VIET.md) · [paper/main_vi.tex](paper/main_vi.tex)

## Quick Overview of Verified Results (`OBSERVED` / `DERIVED`)

All experiments run on the prospective underwriting features of the public French motor portfolio ([Su & Bai, 2020](https://doi.org/10.1371/journal.pone.0238000), $N = 668{,}897$ policies, `24,944` positive-claim contracts, SHA-256 `1aefa1465b667555a9341dc8eca11328a448f585dbebc3a2c4dfab0f9b207941`) over `4 x 5 = 20` rotating cross-validation folds (`60% / 20% / 20%`) and `4` full-portfolio out-of-fold (OOF) evaluations scored on untouched uncapped losses (`experiment/out-v2-20fold/`):

| Finding | Evidence (`OBSERVED` / `DERIVED`) | Artifact |
|---|---|---|
| **Two-stage `FS-HGB` leads at every cap** | OOF Gini `0.4494` (`inf`) to `0.4512` (`50k`), OOF $D_{\mathrm{P10}}$ `1588.03` to `1587.53`, joint minimax winner `0.0720` (`corr`, $S_{\text{unc}}$) | `experiment/out-v2-20fold/oof_results.csv`, `minimax_gini.json` |
| **Single-stage Tweedie boosting gains under capping** | `TW15-HGB` (`50k - inf`): `+0.0097` mean OOF Gini across all `4` reps (`+0.0130, +0.0089, +0.0069, +0.0101`), `p_W = 7.08e-4`, `p_NB = 0.1455` full vs. `p_NB = 0.0204` drop-top-1 $D_{\mathrm{P10}}$; minimax `0.1776 -> 0.1399` (`-21.2%`) | `experiment/out-v2-20fold/pairwise_tests.json` |
| **Multiplicity-controlled inference matters** | At `50k`, `TW15-HGB` (`p_NB = 0.0292`) and `TW19-HGB` (`p_NB = 0.0323`) cross below `0.05` vs.\ `FS-GLM`, yet Holm-12 stays `>= 0.1505` (`0.2625` for `TW15/TW19-HGB`); secondary `TW15-GLM` vs.\ `FS-GLM` Gini swaps stay non-significant (`p_NB = 0.9265`) | `experiment/out-v2-20fold/pairwise_tests.json` |
| **Newton collapse in unregularized `PP-HGB`** | Fold-0 uncapped `lr=0.10, l2=0.0` stops in `10` trees: `raw_bias = 2.7139`, `corr_gini = -0.0624`, $D_{\mathrm{P10}} = 3258.97$; prevented by `lr=0.05` (`0.5354`) or `200k` cap (`0.5279`) | `experiment/out-v2-20fold/pp_hgb_diag.csv` |
| **Uncapped-target & calibration traps** | Raw `50k` models underprice gross portfolio loss by `24.8%` on average across all `6` families (up to `34.1%` OOF for `TW19-HGB`), while `S_cap(raw)` shows `0.8397 -> 0.7678` bias on `FS-HGB`; unrestricted PAVA (`auto`) raises `20`-fold $D_{1.5}$ (`77.29–80.12` to `91.41–299.75`) via left-tail zero-pooling (`94.1%–110.0%` from floor `<= 1.1e-6`) | `experiment/out-v2-20fold/fold_results.csv`, `oof_results.csv` |

## 30-Second Local Verification (No Re-Training Needed)

```bash
pip install -r requirements.txt

# 1. Offline unit tests (7/7 PASS)
python -B -X utf8 -m unittest experiment/test_capping_protocol.py -v

# 2. Data & integrity verifier + 13 forged semantic mutations (13/13 PASS)
python -B -X utf8 experiment/verify_results.py --self-test --dir experiment/out-v2-20fold

# 3. Cross-check paper/main.tex Tables 2-4, inline statistics, and 17/17 references + 5 mutations
python -B -X utf8 experiment/verify_manuscript_claims.py --self-test

# 4. Regenerate paper/figures/ from committed CSV/JSON outputs
python -B -X utf8 experiment/make_figures.py --dir experiment/out-v2-20fold --out-fig-dir paper/figures
```

## Full 20-Fold Reproduction (CPU)

```bash
# Step A: Download and SHA-256 verify Su & Bai (2020) motor dataset (47.6 MB)
python -B -X utf8 experiment/fetch_plos_data.py

# Step B: Smoke check (rep=0, fold=0)
python -B -X utf8 experiment/capping_protocol.py --smoke --out experiment/out-v2-smoke

# Step C: Full 20-fold rotating CV + OOF archiving + Fold-0 PP-HGB diagnostic
python -B -X utf8 experiment/capping_protocol.py --reps 4 --workers 6 --out experiment/out-v2-20fold

# Step D: Verify raw Table 1 counts + all manuscript tables/citations together
python -B -X utf8 experiment/verify_manuscript_claims.py --self-test --csv sources/plos-0238000-motor.csv
```

## Repository Structure

```text
TAIMMA-2027-Actuarial-Capping/
├── TAIMMA2027_Policy_Total_Loss_Capping_Actuarial_Model_Selection.pdf  # Compiled 15-page camera/submission PDF
├── CITATION.cff
├── LICENSE
├── requirements.txt
├── paper/
│   ├── main.tex                     # Springer llncs source
│   ├── main.pdf                     # Identical compiled 15-page PDF
│   ├── references.bib               # 17 Crossref/URL-verified references
│   ├── llncs.cls / splncs04.bst     # Springer LNCS/CCIS style files
│   └── figures/                     # Vector PDF plots generated by make_figures.py
├── experiment/
│   ├── capping_protocol.py          # Full 2x3 x 4-cap x 20-fold rotating CV pipeline
│   ├── make_figures.py              # Publication PDF figure generator
│   ├── fetch_plos_data.py           # SHA-256 dataset downloader/verifier
│   ├── test_capping_protocol.py     # G1 unit contract tests (7/7)
│   ├── verify_results.py            # G2 mutation-rejection verifier (13/13)
│   ├── verify_manuscript_claims.py  # Automated TeX table + inline + BibTeX auditor (5/5)
│   └── out-v2-20fold/               # Committed CSV/JSON/meta artifacts (2,880 fold + 576 OOF rows)
├── evidence/
│   ├── CLAIMS-LEDGER.md             # Formal claims ledger (SCOPE-1..3, C-01..C-04)
│   ├── EXPERIMENTS.md               # Gate logs and tabular evidence summaries
│   └── EVIDENCE-AUDIT.md            # Crossref DOI audit + raw CSV + 6-question reasoning review
└── sources/
    └── README.md                    # Upstream dataset instructions & SHA-256 provenance
```

## Scope Boundaries

All empirical conclusions bind strictly to the processed French motor portfolio (`N = 668,897`, policy-total recorded loss $A_i = N_i S_i$), prospective underwriting features (`Area`, `VehPower`, `VehAge`, `DrivAge`, `BonusMalus`, `VehBrand`, `VehGas`, `LogDensity`, `Region`), and the specified GLM / `HistGradientBoostingRegressor` hyperparameter grids. Per-claim contractual policy limits, longitudinal inflation, and alternative country portfolios are outside this conference manuscript's scope.
