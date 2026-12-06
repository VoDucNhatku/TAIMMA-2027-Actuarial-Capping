# End-to-End Evidence & Citation Audit (`TAIMMA 2027`)

Audit date: 2026-12-06  
Target manuscript: `paper/main.tex` -> `paper/main.pdf` (`15` pages Springer `llncs`, single-blind)

## 1. Live Bibliography & Crossref DOI Check (`17/17` Verified)

All `17` entries in `paper/references.bib` were checked live against `https://api.crossref.org/works/<DOI>` (`14` DOI entries) and HTTP GET (`3` non-DOI JMLR/scikit-learn URLs) on `2026-12-06`, with `0` orphan or uncited keys:

| BibTeX Key | Check Method | Verified Metadata | Status |
|---|---|---|---|
| `SuBai2020` | Crossref DOI | Year `2020`, Vol. `15`, `e0238000` (*PLOS ONE*) | `SUPPORTED` |
| `SmythJorgensen2002` | Crossref DOI | Year `2002`, Vol. `32`, pp. `143–157` (*ASTIN Bulletin*) | `SUPPORTED` |
| `GarridoGenestSchulz2016` | Crossref DOI | Year `2016`, Vol. `70`, pp. `205–215` (*IME*) | `SUPPORTED` |
| `YangQianZou2018` | Crossref DOI | Year `2018`, Vol. `36`, pp. `456–470` (*JBES*) | `SUPPORTED` |
| `Reynkens2017` | Crossref DOI | Year `2017`, Vol. `77`, pp. `65–77` (*IME*) | `SUPPORTED` |
| `Wuthrich2020` | Crossref DOI | Year `2020`, Vol. `10`, pp. `179–202` (*Eur. Actuar. J.*) | `SUPPORTED` |
| `DenuitCharpentierTrufin2021` | Crossref DOI | Year `2021`, Vol. `101`, pp. `485–497` (*IME*) | `SUPPORTED` |
| `FreesMeyersCummings2011` | Crossref DOI | Year `2011`, Vol. `106`, pp. `1085–1098` (*JASA*) | `SUPPORTED` |
| `FreesMeyersCummings2014` | Crossref DOI | Year `2014`, Vol. `81`, pp. `335–366` (*JRI*) | `SUPPORTED` |
| `Friedman2001` | Crossref DOI | Year `2001`, Vol. `29`, pp. `1189–1232` (*Annals of Stats*) | `SUPPORTED` |
| `NadeauBengio2003` | Crossref DOI | Year `2003`, Vol. `52`, pp. `239–281` (*Mach. Learn.*) | `SUPPORTED` |
| `KlugmanPanjerWillmot2008` | Crossref DOI | Year `2008`, Wiley book (*Loss Models*) | `SUPPORTED` |
| `OhlssonJohansson2010` | Crossref DOI | Year `2010`, Springer book (*Non-Life Insurance Pricing*) | `SUPPORTED` |
| `WuthrichZiegel2024` | Crossref DOI | Year `2024`, Vol. `2024`, pp. `279–299` (*Scand. Actuar. J.*) | `SUPPORTED` |
| `Pedregosa2011` | HTTP `200` | `https://jmlr.org/papers/v12/pedregosa11a.html` | `SUPPORTED` |
| `SklearnInsuranceTutorial` | HTTP `200` | `https://scikit-learn.org/stable/auto_examples/linear_model/plot_tweedie_regression_insurance_claims.html` (`year = 2026`) | `SUPPORTED` |
| `BengioGrandvalet2004` | HTTP `200` | `https://www.jmlr.org/papers/v5/grandvalet04a.html` | `SUPPORTED` |

## 2. Six-Question Reasoning Check (`evidence-check`)

| Check Question | Verdict on Manuscript Framing | Evidence Scope |
|---|---|---|
| **1. Scope** | Every result is scoped explicitly to one processed public French portfolio (`N = 668,897`) and the `2 x 3` GLM/HGB grid (`Section 6.4`). Zero universal claims across other lines or multi-country portfolios. | `SUPPORTED` |
| **2. Bound type** | Equations `(3)`–`(5)` state exact observed Hessians and leaf-step bounds (`\gamma_m <= 1` for Stage-2 Gamma when `\lambda_2 = 0`, while noting negative steps can still arise for tiny severities). Test statistics distinguish expectation (`corr` OOF balance) from single-fold spread (`SD = 0.26`). | `SUPPORTED` |
| **3. Counter-example** | Documented transparently: secondary `TW15-GLM` vs `FS-GLM` Gini crossovers (`p_NB = 0.9265`) and unrestricted PAVA failures (`94.1%–110.0%` left-floor deviance blow-up) are reported rather than suppressed. | `SUPPORTED` |
| **4. Control** | Algorithm 1 isolates the cap intervention `c` while keeping `T_tr`-only encoders, `Stage 1` counts, `df = 19` CV splits, and uncapped evaluation target `A_i` fixed. Unmatched Stage-2 (`15/100`) vs Tweedie (`15/200`) leaves and unscaled `\lambda_2` are disclosed as confounders in `Section 6.4(iv)`. | `SUPPORTED` |
| **5. Same problem class** | Policy-total cap `min(A_i, c)` vs contractual per-claim limit is distinguished (`SCOPE-2`, `Section 6.4(i)`), and `S_cap + raw` bias masking (`0.8397 -> 0.7678` uncapped bias ratio = `16.0%–23.2%` shortfall) is explicitly contrasted against `corr`. | `SUPPORTED` |
| **6. Depth vs strength** | Full derivations of Eq. `(5)` (checked against `scikit-learn` `HalfPoissonLoss`/`HalfTweedieLoss`/`HalfGammaLoss`) and `Rep-0` PAVA decomposition directly back every theoretical statement; full `Holm-12` (`>= 0.1505`) bounds overly strong confirmatory superiority phrasing. | `SUPPORTED` |

---
Scope summary: Checked: sources [x] numbers [x] citations [x] reasoning [x]
