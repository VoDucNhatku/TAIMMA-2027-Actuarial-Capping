"""Claim-capping vs actuarial model-selection protocol (v2, frozen 2026-12-05).

Implements a symmetric 2 x 3 estimator matrix (GLM vs HGB x FS, Tweedie-1.5, Tweedie-1.9)
over R repetitions of 5-fold rotating cross-validation (Train 60% / Dev 20% / Test 20%)
on the public French motor dataset (Su & Bai 2020, PLOS ONE 10.1371/journal.pone.0238000).

Run smoke (1 fold):
    python -X utf8 experiment/capping_protocol.py --smoke --out experiment/out-v2-smoke

Run full 20-fold CV (4 reps x 5 folds):
    python -X utf8 experiment/capping_protocol.py --reps 4 --workers 1 --out experiment/out-v2-20fold
"""
import argparse
import hashlib
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn._loss as sk_loss
from scipy import stats
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import GammaRegressor, PoissonRegressor, TweedieRegressor
from sklearn.metrics import mean_poisson_deviance, mean_tweedie_deviance
from sklearn.model_selection import KFold
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

EXPECTED_CSV_SHA256 = "1aefa1465b667555a9341dc8eca11328a448f585dbebc3a2c4dfab0f9b207941"
CSV_PATH = Path("sources/plos-0238000-motor.csv")

# Per Su & Bai (2020) Table 4: Area (1..6) is categorical; BonusMalus and LogDensity are numeric.
CAT_COLS = ["Area", "VehPower", "VehAge", "DrivAge", "VehBrand", "VehGas", "Region"]
NUM_COLS = ["BonusMalus", "LogDensity"]
FEATURE_COLS = CAT_COLS + NUM_COLS
FORBIDDEN_LEAK_COLS = {"IDpol", "ClaimNb", "ClaimSev", "A", "Exposure"}

CAPS = [np.inf, 200000.0, 100000.0, 50000.0]
FAMILIES = ["FS_GLM", "TW15_GLM", "TW19_GLM", "FS_HGB", "TW15_HGB", "TW19_HGB"]
REP_SEEDS = [101, 202, 303, 404]

# Symmetric 2-point regularization grids per model component (frozen after G4 smoke timing).
GLM_FREQ_GRID = [1e-5, 1e-2]
GLM_SEV_GRID = [0.1, 10.0]
GLM_TW_GRID = [0.01, 1.0]
HGB_FREQ_GRID = [0.1, 10.0]
HGB_MONETARY_GRID = [1.0, 50.0]

RATE_FLOOR = 1e-6


def cap_label(cap: float) -> str:
    return "inf" if not np.isfinite(cap) else str(int(cap))


def verify_and_load_data(csv_path: Path = CSV_PATH) -> tuple[pd.DataFrame, str]:
    sha = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    if csv_path == CSV_PATH and sha != EXPECTED_CSV_SHA256:
        raise ValueError(f"CSV SHA-256 mismatch: got {sha}, expected {EXPECTED_CSV_SHA256}")
    d = pd.read_csv(csv_path)
    d.columns = d.columns.str.strip()
    assert len(d) == 668897, f"Unexpected row count: {len(d)}"
    assert d["IDpol"].is_unique, "IDpol must be unique"
    assert not (set(FEATURE_COLS) & FORBIDDEN_LEAK_COLS), "Leakage column in FEATURE_COLS"
    n = d["ClaimNb"].astype(float)
    sev = d["ClaimSev"].astype(float)
    assert (n >= 0).all()
    assert (d["Exposure"] > 0).all()
    assert sev[n > 0].notna().all()
    assert sev[n == 0].isna().all()
    d["A"] = (n * sev).where(n > 0, 0.0)
    assert d["A"].notna().all()
    return d, sha


def make_rotating_splits(n_rows: int, rep_seed: int, n_splits: int = 5) -> list[tuple[np.ndarray, np.ndarray, np.ndarray]]:
    """Return 5 rotating (train_idx, dev_idx, test_idx) tuples partitioning n_rows."""
    kf = KFold(n_splits=n_splits, shuffle=True, random_state=rep_seed)
    folds = [test_idx for _, test_idx in kf.split(np.arange(n_rows))]
    splits = []
    for k in range(n_splits):
        te_idx = folds[k]
        dv_idx = folds[(k + 1) % n_splits]
        tr_idx = np.concatenate([folds[j] for j in range(n_splits) if j not in (k, (k + 1) % n_splits)])
        splits.append((tr_idx, dv_idx, te_idx))
    return splits


def build_preprocessors(tr_df: pd.DataFrame):
    pre_glm = ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), CAT_COLS),
            ("num", StandardScaler(), NUM_COLS),
        ],
        remainder="drop",
    ).fit(tr_df[FEATURE_COLS])
    pre_hgb = ColumnTransformer(
        [
            ("cat", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), CAT_COLS),
            ("num", "passthrough", NUM_COLS),
        ],
        remainder="drop",
    ).fit(tr_df[FEATURE_COLS])
    cat_mask = [True] * len(CAT_COLS) + [False] * len(NUM_COLS)
    return pre_glm, pre_hgb, cat_mask


def lorenz_gini(y_amount: np.ndarray, pred_rate: np.ndarray, exposure: np.ndarray) -> float:
    """Exposure-weighted ordered Lorenz Gini sorted strictly by pure-premium rate with tie grouping."""
    y_amount = np.asarray(y_amount, dtype=np.float64)
    pred_rate = np.asarray(pred_rate, dtype=np.float64)
    exposure = np.asarray(exposure, dtype=np.float64)
    total_y = y_amount.sum()
    total_e = exposure.sum()
    if total_y <= 0.0 or total_e <= 0.0:
        return 0.0
    uniq, inv = np.unique(pred_rate, return_inverse=True)
    if len(uniq) <= 1:
        return 0.0
    grp_e = np.bincount(inv, weights=exposure)
    grp_y = np.bincount(inv, weights=y_amount)
    cum_e = np.r_[0.0, np.cumsum(grp_e) / total_e]
    cum_y = np.r_[0.0, np.cumsum(grp_y) / total_y]
    return float(1.0 - 2.0 * np.trapezoid(cum_y, cum_e))


def two_way_gini(y_amount: np.ndarray, base_rate: np.ndarray, alt_rate: np.ndarray, exposure: np.ndarray) -> float:
    """Frees, Meyers & Cummings (2011, 2014) ordered Lorenz Gini G(B, T) with exact tie aggregation.

    Orders policies by relativity R_i = T(x_i) / B(x_i), accumulating base premium
    B(x_i) * E_i horizontally and realized loss y_i vertically. Scale-invariant in both B and T.
    """
    y_amount = np.asarray(y_amount, dtype=np.float64)
    base_rate_safe = np.maximum(np.asarray(base_rate, dtype=np.float64), RATE_FLOOR)
    alt_rate = np.maximum(np.asarray(alt_rate, dtype=np.float64), RATE_FLOOR)
    base_prem = base_rate_safe * np.asarray(exposure, dtype=np.float64)
    relativity = alt_rate / base_rate_safe
    uniq, inv = np.unique(relativity, return_inverse=True)
    if len(uniq) <= 1 or np.allclose(uniq, uniq[0], rtol=1e-12, atol=1e-12):
        return 0.0
    grp_b = np.bincount(inv, weights=base_prem)
    grp_y = np.bincount(inv, weights=y_amount)
    cum_b = np.r_[0.0, np.cumsum(grp_b) / base_prem.sum()]
    cum_y = np.r_[0.0, np.cumsum(grp_y) / y_amount.sum()]
    return float(1.0 - 2.0 * np.trapezoid(cum_y, cum_b))


def holm_adjust(p_values: list[float]) -> list[float]:
    """Holm-Bonferroni step-down adjusted p-values preserving original order."""
    m = len(p_values)
    if m == 0:
        return []
    order = np.argsort(p_values)
    adj = np.empty(m, dtype=np.float64)
    running_max = 0.0
    for rank, idx in enumerate(order):
        val = min(1.0, float(p_values[idx]) * (m - rank))
        running_max = max(running_max, val)
        adj[idx] = running_max
    return [float(x) for x in adj]


def compute_metrics(a: np.ndarray, rate: np.ndarray, expo: np.ndarray) -> dict[str, float]:
    rate_safe = np.maximum(rate, RATE_FLOOR)
    y_rate = a / expo
    prem = rate_safe * expo
    return {
        "bias": float(prem.sum() / a.sum()),
        "gini": lorenz_gini(a, rate_safe, expo),
        "dev_p10": float(mean_poisson_deviance(y_rate, rate_safe, sample_weight=expo)),
        "dev_tw15": float(mean_tweedie_deviance(y_rate, rate_safe, sample_weight=expo, power=1.5)),
        "dev_tw19": float(mean_tweedie_deviance(y_rate, rate_safe, sample_weight=expo, power=1.9)),
    }


def nadeau_bengio_test(diffs: np.ndarray, train_frac: float = 0.6, eval_frac: float = 0.2) -> dict[str, float]:
    """Nadeau & Bengio (2003) variance-corrected resampled paired t-test across J folds."""
    diffs = np.asarray(diffs, dtype=np.float64)
    j = len(diffs)
    mean_d = float(np.mean(diffs))
    sd_d = float(np.std(diffs, ddof=1))
    var_corr = (1.0 / j + eval_frac / train_frac) * (sd_d ** 2)
    se_corr = float(np.sqrt(max(var_corr, 1e-30)))
    t_stat = float(mean_d / se_corr)
    p_nb = float(2.0 * stats.t.sf(abs(t_stat), df=j - 1))
    try:
        _, p_wilc = stats.wilcoxon(diffs, zero_method="wilcox", alternative="two-sided")
        p_wilc = float(p_wilc)
    except ValueError:
        p_wilc = 1.0
    return {
        "n_folds": int(j),
        "mean_diff": mean_d,
        "sd_diff": sd_d,
        "se_nb": se_corr,
        "t_nb": t_stat,
        "p_nb": p_nb,
        "p_wilcoxon": p_wilc,
    }


def select_best_candidate(
    cands: list[dict],
    a_dv: np.ndarray,
    e_dv: np.ndarray,
    cap: float,
    rule: str,
) -> tuple[int, dict]:
    """Select candidate index strictly on dev data under S_unc or S_cap."""
    best_idx = -1
    best_score = np.inf
    y_dv_unc = a_dv / e_dv
    y_dv_cap = np.minimum(a_dv, cap) / e_dv if np.isfinite(cap) else y_dv_unc
    for idx, c in enumerate(cands):
        rdv = np.maximum(c["r_dv"], RATE_FLOOR)
        if rule == "S_unc":
            kappa = float(a_dv.sum() / (rdv * e_dv).sum())
            score = float(mean_tweedie_deviance(y_dv_unc, np.maximum(rdv * kappa, RATE_FLOOR), sample_weight=e_dv, power=1.5))
        elif rule == "S_cap":
            score = float(mean_tweedie_deviance(y_dv_cap, rdv, sample_weight=e_dv, power=1.5))
        else:
            raise ValueError(f"Unknown selection rule: {rule}")
        if score < best_score:
            best_score = score
            best_idx = idx
    return best_idx, cands[best_idx]


def calibrate_predictions(
    r_dv: np.ndarray,
    r_te: np.ndarray,
    a_dv: np.ndarray,
    e_dv: np.ndarray,
) -> dict[str, tuple[np.ndarray, np.ndarray, float]]:
    """Return dev and test pure-premium rate predictions for raw, corr, and auto."""
    r_dv = np.maximum(r_dv, RATE_FLOOR)
    r_te = np.maximum(r_te, RATE_FLOOR)
    kappa = float(a_dv.sum() / (r_dv * e_dv).sum())
    r_dv_corr = np.maximum(r_dv * kappa, RATE_FLOOR)
    r_te_corr = np.maximum(r_te * kappa, RATE_FLOOR)

    iso = IsotonicRegression(y_min=RATE_FLOOR, out_of_bounds="clip")
    iso.fit(r_dv, a_dv / e_dv, sample_weight=e_dv)
    r_dv_auto_raw = np.maximum(iso.predict(r_dv), RATE_FLOOR)
    r_te_auto_raw = np.maximum(iso.predict(r_te), RATE_FLOOR)
    kappa_auto = float(a_dv.sum() / (r_dv_auto_raw * e_dv).sum())
    r_dv_auto = np.maximum(r_dv_auto_raw * kappa_auto, RATE_FLOOR)
    r_te_auto = np.maximum(r_te_auto_raw * kappa_auto, RATE_FLOOR)

    return {
        "raw": (r_dv, r_te, 1.0),
        "corr": (r_dv_corr, r_te_corr, kappa),
        "auto": (r_dv_auto, r_te_auto, kappa_auto),
    }


def _fit_best_frequency(
    tr_df: pd.DataFrame,
    dv_df: pd.DataFrame,
    Xtr_g, Xdv_g, Xte_g,
    Xtr_h, Xdv_h, Xte_h,
    cat_mask: list[bool],
    fold_seed: int,
) -> dict[str, dict]:
    n_tr = tr_df["ClaimNb"].to_numpy(dtype=np.float64)
    e_tr = tr_df["Exposure"].to_numpy(dtype=np.float64)
    n_dv = dv_df["ClaimNb"].to_numpy(dtype=np.float64)
    e_dv = dv_df["Exposure"].to_numpy(dtype=np.float64)
    y_tr = n_tr / e_tr
    y_dv = n_dv / e_dv

    best_glm = (np.inf, None)
    for alpha in GLM_FREQ_GRID:
        m = PoissonRegressor(alpha=alpha, solver="newton-cholesky", max_iter=500).fit(Xtr_g, y_tr, sample_weight=e_tr)
        dv_p = np.maximum(m.predict(Xdv_g), RATE_FLOOR)
        sc = float(mean_poisson_deviance(y_dv, dv_p, sample_weight=e_dv))
        if sc < best_glm[0]:
            best_glm = (sc, (alpha, dv_p, np.maximum(m.predict(Xte_g), RATE_FLOOR)))

    best_hgb = (np.inf, None)
    for l2 in HGB_FREQ_GRID:
        m = HistGradientBoostingRegressor(
            loss="poisson",
            learning_rate=0.05,
            max_iter=300,
            max_leaf_nodes=31,
            min_samples_leaf=200,
            l2_regularization=l2,
            categorical_features=cat_mask,
            early_stopping=True,
            random_state=fold_seed,
        ).fit(Xtr_h, y_tr, sample_weight=e_tr)
        dv_p = np.maximum(m.predict(Xdv_h), RATE_FLOOR)
        sc = float(mean_poisson_deviance(y_dv, dv_p, sample_weight=e_dv))
        if sc < best_hgb[0]:
            best_hgb = (sc, (l2, dv_p, np.maximum(m.predict(Xte_h), RATE_FLOOR)))

    return {
        "GLM": {"param": best_glm[1][0], "dv": best_glm[1][1], "te": best_glm[1][2]},
        "HGB": {"param": best_hgb[1][0], "dv": best_hgb[1][1], "te": best_hgb[1][2]},
    }


def _fit_candidates_for_cap(
    cap: float,
    tr_df: pd.DataFrame,
    Xtr_g, Xdv_g, Xte_g,
    Xtr_h, Xdv_h, Xte_h,
    cat_mask: list[bool],
    freq_preds: dict[str, dict],
    fold_seed: int,
) -> dict[str, list[dict]]:
    a_tr = tr_df["A"].to_numpy(dtype=np.float64)
    n_tr = tr_df["ClaimNb"].to_numpy(dtype=np.float64)
    e_tr = tr_df["Exposure"].to_numpy(dtype=np.float64)
    pos = n_tr > 0
    ac = np.minimum(a_tr, cap) if np.isfinite(cap) else a_tr
    sev_y = ac[pos] / n_tr[pos]
    sev_w = n_tr[pos]
    pp_y = ac / e_tr

    out: dict[str, list[dict]] = {fam: [] for fam in FAMILIES}

    # 1. FS_GLM
    for a_s in GLM_SEV_GRID:
        m = GammaRegressor(alpha=a_s, solver="newton-cholesky", max_iter=500).fit(Xtr_g[pos], sev_y, sample_weight=sev_w)
        out["FS_GLM"].append({
            "param": f"freq={freq_preds['GLM']['param']},sev={a_s}",
            "r_dv": freq_preds["GLM"]["dv"] * np.maximum(m.predict(Xdv_g), RATE_FLOOR),
            "r_te": freq_preds["GLM"]["te"] * np.maximum(m.predict(Xte_g), RATE_FLOOR),
        })

    # 2 & 3. TW15_GLM, TW19_GLM
    for fam, pw in (("TW15_GLM", 1.5), ("TW19_GLM", 1.9)):
        for a_t in GLM_TW_GRID:
            m = TweedieRegressor(power=pw, link="log", alpha=a_t, solver="newton-cholesky", max_iter=500).fit(
                Xtr_g, pp_y, sample_weight=e_tr
            )
            out[fam].append({
                "param": f"alpha={a_t}",
                "r_dv": np.maximum(m.predict(Xdv_g), RATE_FLOOR),
                "r_te": np.maximum(m.predict(Xte_g), RATE_FLOOR),
            })

    # 4. FS_HGB
    for l2 in HGB_MONETARY_GRID:
        m = HistGradientBoostingRegressor(
            loss="gamma",
            learning_rate=0.05,
            max_iter=300,
            max_leaf_nodes=15,
            min_samples_leaf=100,
            l2_regularization=l2,
            categorical_features=cat_mask,
            early_stopping=True,
            random_state=fold_seed,
        ).fit(Xtr_h[pos], sev_y, sample_weight=sev_w)
        out["FS_HGB"].append({
            "param": f"freq_l2={freq_preds['HGB']['param']},sev_l2={l2}",
            "r_dv": freq_preds["HGB"]["dv"] * np.maximum(m.predict(Xdv_h), RATE_FLOOR),
            "r_te": freq_preds["HGB"]["te"] * np.maximum(m.predict(Xte_h), RATE_FLOOR),
        })

    # 5 & 6. TW15_HGB, TW19_HGB
    for fam, pw in (("TW15_HGB", 1.5), ("TW19_HGB", 1.9)):
        for l2 in HGB_MONETARY_GRID:
            m = HistGradientBoostingRegressor(
                loss=sk_loss.HalfTweedieLoss(power=pw),
                learning_rate=0.05,
                max_iter=300,
                max_leaf_nodes=15,
                min_samples_leaf=200,
                l2_regularization=l2,
                categorical_features=cat_mask,
                early_stopping=True,
                random_state=fold_seed,
            ).fit(Xtr_h, pp_y, sample_weight=e_tr)
            out[fam].append({
                "param": f"l2={l2}",
                "r_dv": np.maximum(m.predict(Xdv_h), RATE_FLOOR),
                "r_te": np.maximum(m.predict(Xte_h), RATE_FLOOR),
            })

    return out


def run_pp_hgb_diagnostic(
    tr_df: pd.DataFrame, dv_df: pd.DataFrame, te_df: pd.DataFrame,
    Xtr_h, Xdv_h, Xte_h, cat_mask: list[bool], fold_seed: int,
) -> list[dict]:
    """Fold-0 diagnostic documenting Poisson direct-loss Newton overflow vs L2 damping."""
    a_tr = tr_df["A"].to_numpy(dtype=np.float64)
    e_tr = tr_df["Exposure"].to_numpy(dtype=np.float64)
    a_dv = dv_df["A"].to_numpy(dtype=np.float64)
    e_dv = dv_df["Exposure"].to_numpy(dtype=np.float64)
    a_te = te_df["A"].to_numpy(dtype=np.float64)
    e_te = te_df["Exposure"].to_numpy(dtype=np.float64)
    diag_rows = []
    for cap in [np.inf, 200000.0]:
        ac = np.minimum(a_tr, cap) if np.isfinite(cap) else a_tr
        for lr, l2 in [(0.1, 0.0), (0.05, 0.0), (0.05, 10.0), (0.05, 100.0)]:
            m = HistGradientBoostingRegressor(
                loss="poisson",
                learning_rate=lr,
                max_iter=300,
                max_leaf_nodes=15,
                min_samples_leaf=200,
                l2_regularization=l2,
                categorical_features=cat_mask,
                early_stopping=True,
                random_state=fold_seed,
            ).fit(Xtr_h, ac / e_tr, sample_weight=e_tr)
            rdv = m.predict(Xdv_h)
            rte = m.predict(Xte_h)
            raw_bias = float((rte * e_te).sum() / a_te.sum())
            finite = bool(np.isfinite(raw_bias) and raw_bias < 1e6 and np.isfinite(rte).all())
            row = {
                "cap": cap_label(cap),
                "lr": lr,
                "l2": l2,
                "n_iter": int(m.n_iter_),
                "finite_bounded": finite,
                "raw_bias": raw_bias if np.isfinite(raw_bias) else float("inf"),
                "max_pred_rate": float(np.max(rte)),
            }
            if finite:
                scale = float(a_dv.sum() / (np.maximum(rdv, RATE_FLOOR) * e_dv).sum())
                mc = compute_metrics(a_te, np.maximum(rte * scale, RATE_FLOOR), e_te)
                row.update({"corr_bias": mc["bias"], "corr_gini": mc["gini"], "corr_dev_p10": mc["dev_p10"]})
            else:
                row.update({"corr_bias": np.nan, "corr_gini": np.nan, "corr_dev_p10": np.nan})
            diag_rows.append(row)
    return diag_rows


def run_one_fold(args: tuple) -> dict:
    rep_idx, fold_idx, rep_seed, tr_idx, dv_idx, te_idx, d_df, save_oof = args
    t0 = time.time()
    fold_seed = rep_seed * 10 + fold_idx

    tr_df = d_df.iloc[tr_idx]
    dv_df = d_df.iloc[dv_idx]
    te_df = d_df.iloc[te_idx]

    pre_glm, pre_hgb, cat_mask = build_preprocessors(tr_df)
    Xtr_g, Xdv_g, Xte_g = pre_glm.transform(tr_df[FEATURE_COLS]), pre_glm.transform(dv_df[FEATURE_COLS]), pre_glm.transform(te_df[FEATURE_COLS])
    Xtr_h, Xdv_h, Xte_h = pre_hgb.transform(tr_df[FEATURE_COLS]), pre_hgb.transform(dv_df[FEATURE_COLS]), pre_hgb.transform(te_df[FEATURE_COLS])

    a_dv = dv_df["A"].to_numpy(dtype=np.float64)
    e_dv = dv_df["Exposure"].to_numpy(dtype=np.float64)
    a_te = te_df["A"].to_numpy(dtype=np.float64)
    e_te = te_df["Exposure"].to_numpy(dtype=np.float64)

    order_te = np.argsort(a_te)
    keep_drop1 = np.ones(len(te_df), dtype=bool)
    keep_drop1[order_te[-1]] = False
    keep_drop5 = np.ones(len(te_df), dtype=bool)
    keep_drop5[order_te[-5:]] = False

    n_tail_200 = int((a_te > 200000.0).sum())
    top1_share = float(a_te.max() / a_te.sum())
    top5_share = float(a_te[order_te[-5:]].sum() / a_te.sum())

    freq_preds = _fit_best_frequency(tr_df, dv_df, Xtr_g, Xdv_g, Xte_g, Xtr_h, Xdv_h, Xte_h, cat_mask, fold_seed)

    fold_rows = []
    oof_store: dict[tuple[str, str, str, str], np.ndarray] = {}

    for cap in CAPS:
        clab = cap_label(cap)
        cands_by_fam = _fit_candidates_for_cap(
            cap, tr_df, Xtr_g, Xdv_g, Xte_g, Xtr_h, Xdv_h, Xte_h, cat_mask, freq_preds, fold_seed
        )
        for fam in FAMILIES:
            cands = cands_by_fam[fam]
            idx_unc, win_unc = select_best_candidate(cands, a_dv, e_dv, cap, "S_unc")
            idx_cap, win_cap = select_best_candidate(cands, a_dv, e_dv, cap, "S_cap")

            for sel_rule, idx_sel, win in (("S_unc", idx_unc, win_unc), ("S_cap", idx_cap, win_cap)):
                cals = calibrate_predictions(win["r_dv"], win["r_te"], a_dv, e_dv)
                for cal_mode, (rdv_c, rte_c, kappa) in cals.items():
                    m_full = compute_metrics(a_te, rte_c, e_te)
                    m_d1 = compute_metrics(a_te[keep_drop1], rte_c[keep_drop1], e_te[keep_drop1])
                    m_d5 = compute_metrics(a_te[keep_drop5], rte_c[keep_drop5], e_te[keep_drop5])
                    if np.isfinite(cap):
                        m_cap_te = compute_metrics(np.minimum(a_te, cap), rte_c, e_te)
                    else:
                        m_cap_te = m_full

                    # Dev metrics for cross-family selection auditing
                    dv_unc_m = compute_metrics(a_dv, rdv_c, e_dv)
                    if np.isfinite(cap):
                        dv_cap_m = compute_metrics(np.minimum(a_dv, cap), rdv_c, e_dv)
                    else:
                        dv_cap_m = dv_unc_m

                    fold_rows.append({
                        "rep": rep_idx,
                        "fold": fold_idx,
                        "rep_seed": rep_seed,
                        "cap": clab,
                        "family": fam,
                        "sel_rule": sel_rule,
                        "cal_mode": cal_mode,
                        "sel_cand_idx": int(idx_sel),
                        "sel_disagree_within": int(idx_unc != idx_cap),
                        "sel_param": win["param"],
                        "kappa": float(kappa),
                        "bias": m_full["bias"],
                        "gini": m_full["gini"],
                        "dev_p10": m_full["dev_p10"],
                        "dev_tw15": m_full["dev_tw15"],
                        "dev_tw19": m_full["dev_tw19"],
                        "bias_drop1": m_d1["bias"],
                        "gini_drop1": m_d1["gini"],
                        "dev_p10_drop1": m_d1["dev_p10"],
                        "dev_tw15_drop1": m_d1["dev_tw15"],
                        "bias_drop5": m_d5["bias"],
                        "gini_drop5": m_d5["gini"],
                        "dev_p10_drop5": m_d5["dev_p10"],
                        "dev_tw15_drop5": m_d5["dev_tw15"],
                        "capped_bias": m_cap_te["bias"],
                        "capped_gini": m_cap_te["gini"],
                        "capped_dev_tw15": m_cap_te["dev_tw15"],
                        "dev_unc_tw15": dv_unc_m["dev_tw15"],
                        "dev_cap_tw15": dv_cap_m["dev_tw15"],
                        "n_test_gt200k": n_tail_200,
                        "test_top1_share": top1_share,
                        "test_top5_share": top5_share,
                    })
                    if save_oof:
                        oof_store[(sel_rule, clab, fam, cal_mode)] = rte_c.astype(np.float32)

    pp_diag = []
    if rep_idx == 0 and fold_idx == 0:
        pp_diag = run_pp_hgb_diagnostic(tr_df, dv_df, te_df, Xtr_h, Xdv_h, Xte_h, cat_mask, fold_seed)

    elapsed = time.time() - t0
    print(f"[fold rep={rep_idx} k={fold_idx}] finished in {elapsed:.1f}s (tail>200k={n_tail_200}, top1={top1_share:.4f})", flush=True)
    return {
        "rep": rep_idx,
        "fold": fold_idx,
        "te_idx": te_idx,
        "fold_rows": fold_rows,
        "oof_store": oof_store,
        "pp_diag": pp_diag,
        "elapsed_s": elapsed,
    }


def analyze_oof_and_minimax(
    d_df: pd.DataFrame,
    oof_by_rep: dict[int, dict[tuple[str, str, str, str], np.ndarray]],
) -> tuple[pd.DataFrame, dict]:
    a_all = d_df["A"].to_numpy(dtype=np.float64)
    e_all = d_df["Exposure"].to_numpy(dtype=np.float64)
    order_all = np.argsort(a_all)
    keep_d1 = np.ones(len(a_all), dtype=bool)
    keep_d1[order_all[-1]] = False
    keep_d5 = np.ones(len(a_all), dtype=bool)
    keep_d5[order_all[-5:]] = False

    oof_rows = []
    minimax_summary: dict = {"within_cap_corr": {}, "cross_cap_corr": {}}

    for rep_idx, store in sorted(oof_by_rep.items()):
        for (sel_rule, clab, fam, cal_mode), pred in store.items():
            p64 = pred.astype(np.float64)
            m_f = compute_metrics(a_all, p64, e_all)
            m_1 = compute_metrics(a_all[keep_d1], p64[keep_d1], e_all[keep_d1])
            m_5 = compute_metrics(a_all[keep_d5], p64[keep_d5], e_all[keep_d5])
            oof_rows.append({
                "rep": rep_idx,
                "sel_rule": sel_rule,
                "cap": clab,
                "family": fam,
                "cal_mode": cal_mode,
                "n_policies": int(len(p64)),
                "oof_bias": m_f["bias"],
                "oof_gini": m_f["gini"],
                "oof_dev_p10": m_f["dev_p10"],
                "oof_dev_tw15": m_f["dev_tw15"],
                "oof_dev_tw19": m_f["dev_tw19"],
                "oof_gini_drop1": m_1["gini"],
                "oof_dev_p10_drop1": m_1["dev_p10"],
                "oof_gini_drop5": m_5["gini"],
                "oof_dev_p10_drop5": m_5["dev_p10"],
            })

    # Compute Frees-Meyers-Cummings two-way Gini matrices averaged across repetitions
    for clab in [cap_label(c) for c in CAPS]:
        mats = []
        for rep_idx, store in sorted(oof_by_rep.items()):
            mat = np.zeros((len(FAMILIES), len(FAMILIES)), dtype=np.float64)
            for i, bf in enumerate(FAMILIES):
                b_pred = store[("S_unc", clab, bf, "corr")].astype(np.float64)
                for j, tf in enumerate(FAMILIES):
                    if i == j:
                        continue
                    t_pred = store[("S_unc", clab, tf, "corr")].astype(np.float64)
                    mat[i, j] = two_way_gini(a_all, b_pred, t_pred, e_all)
            mats.append(mat)
        mean_mat = np.mean(mats, axis=0)
        max_vuln = {FAMILIES[i]: float(np.max(np.delete(mean_mat[i], i))) for i in range(len(FAMILIES))}
        minimax_winner = min(max_vuln, key=max_vuln.get)
        minimax_summary["within_cap_corr"][clab] = {
            "families": FAMILIES,
            "mean_matrix": mean_mat.round(6).tolist(),
            "max_vulnerability": max_vuln,
            "minimax_winner": minimax_winner,
        }

    # Joint 12-tariff minimax: 6 uncapped vs 6 capped-50k (S_unc, corr)
    joint_keys = [("inf", f) for f in FAMILIES] + [("50000", f) for f in FAMILIES]
    joint_labels = [f"{c}:{f}" for c, f in joint_keys]
    jmats = []
    for rep_idx, store in sorted(oof_by_rep.items()):
        jmat = np.zeros((len(joint_keys), len(joint_keys)), dtype=np.float64)
        for i, (bc, bf) in enumerate(joint_keys):
            b_pred = store[("S_unc", bc, bf, "corr")].astype(np.float64)
            for j, (tc, tf) in enumerate(joint_keys):
                if i == j:
                    continue
                t_pred = store[("S_unc", tc, tf, "corr")].astype(np.float64)
                jmat[i, j] = two_way_gini(a_all, b_pred, t_pred, e_all)
        jmats.append(jmat)
    mean_jmat = np.mean(jmats, axis=0)
    j_vuln = {joint_labels[i]: float(np.max(np.delete(mean_jmat[i], i))) for i in range(len(joint_labels))}
    minimax_summary["cross_cap_corr"]["inf_vs_50k"] = {
        "labels": joint_labels,
        "mean_matrix": mean_jmat.round(6).tolist(),
        "max_vulnerability": j_vuln,
        "minimax_winner": min(j_vuln, key=j_vuln.get),
    }

    return pd.DataFrame(oof_rows), minimax_summary


def compute_pairwise_tests(fold_df: pd.DataFrame) -> dict:
    """Compute Nadeau-Bengio corrected t-tests across all 20 folds for key hypotheses."""
    tests: dict = {"within_family_cap_vs_inf": {}, "cross_family_tw_vs_fsglm": {}, "selection_regret": {}}
    sub = fold_df[(fold_df["sel_rule"] == "S_unc")].sort_values(["rep", "fold"])

    # 1. Within each (family, cal_mode): capped (200k, 100k, 50k) minus uncapped (inf)
    for cal_mode in ("corr", "auto"):
        tests["within_family_cap_vs_inf"][cal_mode] = {}
        for fam in FAMILIES:
            tests["within_family_cap_vs_inf"][cal_mode][fam] = {}
            base = sub[(sub["family"] == fam) & (sub["cal_mode"] == cal_mode) & (sub["cap"] == "inf")]
            for clab in ("200000", "100000", "50000"):
                tgt = sub[(sub["family"] == fam) & (sub["cal_mode"] == cal_mode) & (sub["cap"] == clab)]
                res = {}
                for met in ("gini", "dev_p10", "dev_tw15", "gini_drop1", "dev_p10_drop1", "gini_drop5", "dev_p10_drop5"):
                    res[met] = nadeau_bengio_test(tgt[met].to_numpy() - base[met].to_numpy())
                tests["within_family_cap_vs_inf"][cal_mode][fam][clab] = res

    # 2. Cross-family rank reversal: TW15_HGB and TW19_HGB minus FS_GLM at each cap
    for cal_mode in ("corr", "auto"):
        tests["cross_family_tw_vs_fsglm"][cal_mode] = {}
        for clab in ("inf", "200000", "100000", "50000"):
            fs_g = sub[(sub["family"] == "FS_GLM") & (sub["cal_mode"] == cal_mode) & (sub["cap"] == clab)]
            tests["cross_family_tw_vs_fsglm"][cal_mode][clab] = {}
            for tw_fam in ("TW15_HGB", "TW19_HGB", "FS_HGB"):
                tw = sub[(sub["family"] == tw_fam) & (sub["cal_mode"] == cal_mode) & (sub["cap"] == clab)]
                res = {}
                for met in ("gini", "dev_p10", "dev_tw15", "gini_drop1", "dev_p10_drop1"):
                    res[met] = nadeau_bengio_test(tw[met].to_numpy() - fs_g[met].to_numpy())
                tests["cross_family_tw_vs_fsglm"][cal_mode][clab][tw_fam] = res

    # 3. Cross-family model-selection outcome: pick winning family on dev under S_cap(raw) vs S_unc(corr)
    s_cap_raw = fold_df[(fold_df["sel_rule"] == "S_cap") & (fold_df["cal_mode"] == "raw")].sort_values(["rep", "fold"])
    s_unc_corr = fold_df[(fold_df["sel_rule"] == "S_unc") & (fold_df["cal_mode"] == "corr")].sort_values(["rep", "fold"])
    for clab in ("inf", "200000", "100000", "50000"):
        regret_bias = []
        regret_p10 = []
        arch_flips = 0
        for r in sorted(fold_df["rep"].unique()):
            for k in sorted(fold_df["fold"].unique()):
                g1 = s_cap_raw[(s_cap_raw["rep"] == r) & (s_cap_raw["fold"] == k) & (s_cap_raw["cap"] == clab)]
                g2 = s_unc_corr[(s_unc_corr["rep"] == r) & (s_unc_corr["fold"] == k) & (s_unc_corr["cap"] == clab)]
                w1 = g1.loc[g1["dev_cap_tw15"].idxmin()]
                w2 = g2.loc[g2["dev_unc_tw15"].idxmin()]
                if w1["family"] != w2["family"]:
                    arch_flips += 1
                regret_bias.append(float(abs(w1["bias"] - 1.0) - abs(w2["bias"] - 1.0)))
                regret_p10.append(float(w1["dev_p10"] - w2["dev_p10"]))
        tests["selection_regret"][clab] = {
            "n_folds": len(regret_p10),
            "arch_disagreements": arch_flips,
            "abs_bias_error_diff": nadeau_bengio_test(np.array(regret_bias)),
            "dev_p10_regret": nadeau_bengio_test(np.array(regret_p10)),
        }

    # 4. Holm-Bonferroni across the 12 Table-2 cross-family comparisons vs FS_GLM (corr)
    labels_12 = []
    pvals_gini_12 = []
    pvals_p10_12 = []
    for clab in ("inf", "200000", "100000", "50000"):
        for tw_fam in ("FS_HGB", "TW15_HGB", "TW19_HGB"):
            labels_12.append(f"{clab}:{tw_fam}")
            pvals_gini_12.append(tests["cross_family_tw_vs_fsglm"]["corr"][clab][tw_fam]["gini"]["p_nb"])
            pvals_p10_12.append(tests["cross_family_tw_vs_fsglm"]["corr"][clab][tw_fam]["dev_p10"]["p_nb"])
    tests["cross_family_tw_vs_fsglm_holm_12"] = {
        lbl: {"gini_p_nb": g_raw, "gini_p_nb_holm": g_adj, "dev_p10_p_nb": d_raw, "dev_p10_p_nb_holm": d_adj}
        for lbl, g_raw, g_adj, d_raw, d_adj in zip(
            labels_12, pvals_gini_12, holm_adjust(pvals_gini_12), pvals_p10_12, holm_adjust(pvals_p10_12)
        )
    }

    # 5. Cross-architecture cap interaction: (TW_HGB(50k) - TW_HGB(inf)) - (FS_HGB(50k) - FS_HGB(inf))
    tests["cross_arch_interaction_50k_minus_inf"] = {}
    fs_inf = sub[(sub["family"] == "FS_HGB") & (sub["cal_mode"] == "corr") & (sub["cap"] == "inf")]
    fs_50k = sub[(sub["family"] == "FS_HGB") & (sub["cal_mode"] == "corr") & (sub["cap"] == "50000")]
    for tw_fam in ("TW15_HGB", "TW19_HGB"):
        tw_inf = sub[(sub["family"] == tw_fam) & (sub["cal_mode"] == "corr") & (sub["cap"] == "inf")]
        tw_50k = sub[(sub["family"] == tw_fam) & (sub["cal_mode"] == "corr") & (sub["cap"] == "50000")]
        tests["cross_arch_interaction_50k_minus_inf"][tw_fam] = {
            met: nadeau_bengio_test(
                (tw_50k[met].to_numpy() - tw_inf[met].to_numpy()) - (fs_50k[met].to_numpy() - fs_inf[met].to_numpy())
            )
            for met in ("gini", "dev_p10", "dev_tw15")
        }

    return tests


def _init_worker(threads_per_worker: int):
    t = str(max(1, threads_per_worker))
    os.environ["OMP_NUM_THREADS"] = t
    os.environ["OPENBLAS_NUM_THREADS"] = t
    os.environ["MKL_NUM_THREADS"] = t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=4)
    ap.add_argument("--smoke", action="store_true", help="Run only rep=0, fold=0")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", default="experiment/out-v2-20fold")
    args = ap.parse_args()

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    d_df, sha = verify_and_load_data()
    t_all = time.time()

    rep_seeds = REP_SEEDS[:1] if args.smoke else REP_SEEDS[: args.reps]
    tasks = []
    for rep_idx, rep_seed in enumerate(rep_seeds):
        splits = make_rotating_splits(len(d_df), rep_seed)
        if args.smoke:
            splits = splits[:1]
        for fold_idx, (tr_idx, dv_idx, te_idx) in enumerate(splits):
            save_oof = not args.smoke
            tasks.append((rep_idx, fold_idx, rep_seed, tr_idx, dv_idx, te_idx, d_df, save_oof))

    all_fold_rows = []
    pp_diag_rows = []
    oof_by_rep: dict[int, dict[tuple[str, str, str, str], np.ndarray]] = {}

    if args.workers <= 1:
        results = [run_one_fold(t) for t in tasks]
    else:
        results = []
        threads = max(1, (os.cpu_count() or 12) // args.workers)
        with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker, initargs=(threads,)) as ex:
            futs = [ex.submit(run_one_fold, t) for t in tasks]
            for fut in as_completed(futs):
                results.append(fut.result())

    for res in results:
        all_fold_rows.extend(res["fold_rows"])
        if res["pp_diag"]:
            pp_diag_rows = res["pp_diag"]
        if res["oof_store"]:
            r = res["rep"]
            if r not in oof_by_rep:
                oof_by_rep[r] = {k: np.empty(len(d_df), dtype=np.float32) for k in res["oof_store"]}
            te_idx = res["te_idx"]
            for k, vec in res["oof_store"].items():
                oof_by_rep[r][k][te_idx] = vec

    fold_df = pd.DataFrame(all_fold_rows).sort_values(["rep", "fold", "cap", "family", "sel_rule", "cal_mode"]).reset_index(drop=True)
    fold_df.to_csv(out_dir / "fold_results.csv", index=False)

    if pp_diag_rows:
        pd.DataFrame(pp_diag_rows).to_csv(out_dir / "pp_hgb_diag.csv", index=False)

    if not args.smoke:
        oof_df, minimax_summary = analyze_oof_and_minimax(d_df, oof_by_rep)
        oof_df.to_csv(out_dir / "oof_results.csv", index=False)
        (out_dir / "minimax_gini.json").write_text(json.dumps(minimax_summary, indent=2), encoding="utf-8")

        # Evaluate mechanical OOF constant-dev-mean baseline across the 4 repetitions
        a_all = d_df["A"].to_numpy(dtype=np.float64)
        e_all = d_df["Exposure"].to_numpy(dtype=np.float64)
        const_oof_metrics = []
        for rep_idx, rep_seed in enumerate(rep_seeds):
            const_pred = np.empty(len(d_df), dtype=np.float64)
            for _, dv_idx, te_idx in make_rotating_splits(len(d_df), rep_seed):
                const_pred[te_idx] = max(float(a_all[dv_idx].sum() / e_all[dv_idx].sum()), RATE_FLOOR)
            const_oof_metrics.append(compute_metrics(a_all, const_pred, e_all))

        pairwise = compute_pairwise_tests(fold_df)
        pairwise["constant_dev_mean_oof_check"] = {
            "per_rep": const_oof_metrics,
            "bias_min": float(min(m["bias"] for m in const_oof_metrics)),
            "bias_max": float(max(m["bias"] for m in const_oof_metrics)),
            "bias_sd": float(np.std([m["bias"] for m in const_oof_metrics], ddof=1)),
        }
        (out_dir / "pairwise_tests.json").write_text(json.dumps(pairwise, indent=2), encoding="utf-8")

        # Save S_unc corr/auto OOF prediction arrays for all repetitions
        for r_idx, store in sorted(oof_by_rep.items()):
            rep_save = {
                f"{sel}__{clab}__{fam}__{cal}": vec
                for (sel, clab, fam, cal), vec in store.items()
                if sel == "S_unc" and cal in ("corr", "auto")
            }
            np.savez_compressed(out_dir / f"rep{r_idx}_oof_preds.npz", **rep_save)

    meta = {
        "csv_sha256": sha,
        "rows": int(len(d_df)),
        "smoke": bool(args.smoke),
        "n_reps": len(rep_seeds),
        "n_folds_total": len(tasks),
        "rep_seeds": rep_seeds,
        "caps": [cap_label(c) for c in CAPS],
        "families": FAMILIES,
        "cat_cols": CAT_COLS,
        "num_cols": NUM_COLS,
        "wall_seconds": float(time.time() - t_all),
    }
    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"COMPLETED out={out_dir} total_time={meta['wall_seconds']:.1f}s rows={len(fold_df)}")


if __name__ == "__main__":
    main()
