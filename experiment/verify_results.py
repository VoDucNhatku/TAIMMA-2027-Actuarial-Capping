"""Results integrity verifier & mutation-rejection tester (G2) for out-v2-* outputs."""
import argparse
import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd

EXPECTED_CSV_SHA256 = "1aefa1465b667555a9341dc8eca11328a448f585dbebc3a2c4dfab0f9b207941"
NUM_COLS_FOLD = [
    "kappa", "bias", "gini", "dev_p10", "dev_tw15", "dev_tw19",
    "bias_drop1", "gini_drop1", "dev_p10_drop1", "dev_tw15_drop1",
    "bias_drop5", "gini_drop5", "dev_p10_drop5", "dev_tw15_drop5",
]


def validate_outputs(
    meta: dict,
    fold_df: pd.DataFrame,
    oof_df: pd.DataFrame | None = None,
    minimax: dict | None = None,
    pairwise: dict | None = None,
    smoke: bool = False,
    out_dir: Path | None = None,
) -> list[str]:
    errors: list[str] = []
    if meta.get("csv_sha256") != EXPECTED_CSV_SHA256:
        errors.append("M1: csv_sha256 mismatch")
    if meta.get("rows") != 668897:
        errors.append(f"M1: expected 668897 rows, got {meta.get('rows')}")

    expected_folds = 1 if smoke else 20
    actual_folds = fold_df[["rep", "fold"]].drop_duplicates().shape[0]
    if actual_folds != expected_folds:
        errors.append(f"M2: expected {expected_folds} folds, got {actual_folds}")

    expected_rows = expected_folds * 4 * 6 * 2 * 3  # folds * caps * families * sel_rules * cal_modes
    if len(fold_df) != expected_rows:
        errors.append(f"M2: expected {expected_rows} fold_df rows, got {len(fold_df)}")

    for c in NUM_COLS_FOLD:
        vals = fold_df[c].to_numpy(dtype=np.float64)
        if not np.isfinite(vals).all():
            errors.append(f"M4: non-finite values in fold_df[{c}]")

    # Scale-invariance check: global multiplicative balance corr must keep identical Gini to raw
    raw_df = fold_df[fold_df["cal_mode"] == "raw"].sort_values(["rep", "fold", "cap", "family", "sel_rule"])
    corr_df = fold_df[fold_df["cal_mode"] == "corr"].sort_values(["rep", "fold", "cap", "family", "sel_rule"])
    max_gini_diff = float(np.max(np.abs(raw_df["gini"].to_numpy() - corr_df["gini"].to_numpy())))
    if max_gini_diff > 1e-10:
        errors.append(f"M3: corr Gini diverges from raw Gini by {max_gini_diff}")

    if fold_df.duplicated(subset=["rep", "fold", "cap", "family", "sel_rule", "cal_mode"]).any():
        errors.append("M12: duplicate composite keys in fold_df")

    if not smoke:
        expected_fams = {"FS_GLM", "TW15_GLM", "TW19_GLM", "FS_HGB", "TW15_HGB", "TW19_HGB"}
        expected_caps = {"inf", "200000", "100000", "50000"}
        if set(fold_df["family"].unique()) != expected_fams:
            errors.append(f"M2: incomplete fold_df families: {set(fold_df['family'].unique())}")
        if oof_df is None or len(oof_df) != 576:
            errors.append(f"M8: expected 576 OOF rows, got {0 if oof_df is None else len(oof_df)}")
        else:
            if oof_df.duplicated(subset=["rep", "sel_rule", "cap", "family", "cal_mode"]).any():
                errors.append("M12: duplicate composite keys in oof_df")
            if not (oof_df["n_policies"] == 668897).all():
                errors.append("M5: OOF n_policies != 668897")
            if set(oof_df["cap"].astype(str).unique()) != expected_caps:
                errors.append(f"M9: incomplete OOF caps: {set(oof_df['cap'].astype(str).unique())}")
            if not np.isfinite(oof_df[["oof_bias", "oof_gini", "oof_dev_p10", "oof_dev_tw15"]].to_numpy()).all():
                errors.append("M4: non-finite OOF metrics")
            if (oof_df["oof_gini"] >= 0.90).any() or (oof_df["oof_gini"] <= 0.0).any():
                errors.append("M6: forged/implausible OOF Gini outside (0, 0.90)")
            if float(oof_df["oof_gini"].std()) <= 1e-3:
                errors.append("M10: flat/degenerate OOF Gini dispersion")
            if abs(float(oof_df["oof_gini"].mean()) - float(fold_df["gini"].mean())) >= 0.05:
                errors.append("M10: OOF vs fold mean Gini drift >= 0.05")
        if minimax is None or not minimax.get("within_cap_corr") or not minimax.get("cross_cap_corr"):
            errors.append("M5: missing or empty minimax keys")
        elif "inf" not in minimax["within_cap_corr"] or "inf_vs_50k" not in minimax["cross_cap_corr"]:
            errors.append("M11: missing nested minimax subkeys")
        if pairwise is None or not pairwise.get("within_family_cap_vs_inf"):
            errors.append("M5: missing or empty pairwise keys")
        elif "corr" not in pairwise["within_family_cap_vs_inf"] or "cross_family_tw_vs_fsglm_holm_12" not in pairwise:
            errors.append("M11: missing nested pairwise subkeys")
        else:
            corr_pw = pairwise["within_family_cap_vs_inf"]["corr"]
            for fam in expected_fams:
                fobj = corr_pw.get(fam, {})
                g_p = fobj.get("50000", {}).get("gini", {}).get("p_nb", None) if isinstance(fobj.get("50000"), dict) else None
                if g_p is None or not np.isfinite(g_p) or not (0.0 <= float(g_p) <= 1.0):
                    errors.append(f"M13: invalid pairwise corr gini p_nb for {fam}")
        if out_dir is not None and (out_dir / "rep0_oof_preds.npz").exists():
            npz = np.load(out_dir / "rep0_oof_preds.npz")
            if len(npz.files) != 48 or "S_unc__inf__FS_GLM__corr" not in npz:
                errors.append("M11: incomplete rep0_oof_preds.npz")
            else:
                vec = npz["S_unc__inf__FS_GLM__corr"]
                if len(vec) != 668897 or not np.isfinite(vec).all() or float(vec.min()) <= 0.0:
                    errors.append("M11: invalid vector inside rep0_oof_preds.npz")

    return errors


def run_self_test() -> None:
    # Build clean synthetic payload matching non-smoke schema
    reps = 4
    folds = 5
    rows = []
    oof_rows = []
    for r in range(reps):
        for c in ("inf", "200000", "100000", "50000"):
            for fam_idx, fam in enumerate(("FS_GLM", "TW15_GLM", "TW19_GLM", "FS_HGB", "TW15_HGB", "TW19_HGB")):
                for sr in ("S_unc", "S_cap"):
                    for cal in ("raw", "corr", "auto"):
                        g_val = 0.42 + 0.005 * fam_idx
                        oof_rows.append({
                            "rep": r, "sel_rule": sr, "cap": c, "family": fam, "cal_mode": cal,
                            "n_policies": 668897, "oof_bias": 1.0, "oof_gini": g_val,
                            "oof_dev_p10": 1200.0, "oof_dev_tw15": 72.0,
                        })
                        for k in range(folds):
                            rows.append({
                                "rep": r, "fold": k, "cap": c, "family": fam, "sel_rule": sr, "cal_mode": cal,
                                "kappa": 1.0, "bias": 1.0, "gini": g_val, "dev_p10": 1200.0, "dev_tw15": 72.0, "dev_tw19": 33.0,
                                "bias_drop1": 1.0, "gini_drop1": g_val, "dev_p10_drop1": 1190.0, "dev_tw15_drop1": 71.0,
                                "bias_drop5": 1.0, "gini_drop5": g_val, "dev_p10_drop5": 1180.0, "dev_tw15_drop5": 70.0,
                            })
    base_meta = {"csv_sha256": EXPECTED_CSV_SHA256, "rows": 668897}
    base_fold = pd.DataFrame(rows)
    base_oof = pd.DataFrame(oof_rows)
    base_mm = {"within_cap_corr": {"inf": {"ok": True}}, "cross_cap_corr": {"inf_vs_50k": {"ok": True}}}
    base_pw = {
        "within_family_cap_vs_inf": {
            "corr": {fam: {"50000": {"gini": {"p_nb": 0.5}}} for fam in ("FS_GLM", "TW15_GLM", "TW19_GLM", "FS_HGB", "TW15_HGB", "TW19_HGB")}
        },
        "cross_family_tw_vs_fsglm_holm_12": {"ok": True},
    }
    assert validate_outputs(base_meta, base_fold, base_oof, base_mm, base_pw, smoke=False) == []

    # 13 forged semantic mutations — verifier MUST reject all 13
    m1 = copy.deepcopy(base_meta); m1["csv_sha256"] = "0" * 64
    m2 = base_fold[base_fold["fold"] != 4].copy()
    m3 = base_fold.copy(); m3.loc[m3["cal_mode"] == "corr", "gini"] += 0.01
    m4 = base_fold.copy(); m4.loc[0, "dev_tw15"] = np.nan
    m5 = base_oof.copy(); m5["n_policies"] = 668896
    m6 = base_oof.copy(); m6.loc[0, "oof_gini"] = 0.99
    m7_mm = {"within_cap_corr": {}, "cross_cap_corr": {}}
    m8 = base_oof.iloc[:-1].copy()
    m9 = base_oof.copy(); m9["cap"] = m9["cap"].replace({"50000": "100000"})
    m10 = base_oof.copy(); m10["oof_gini"] = 0.43
    m11_pw = {"within_family_cap_vs_inf": {"FS_GLM": {}}, "cross_family_tw_vs_fsglm_holm_12": {}}
    m12 = base_oof.copy(); m12.iloc[0] = m12.iloc[1]
    m13_pw = copy.deepcopy(base_pw); m13_pw["within_family_cap_vs_inf"]["corr"]["TW15_HGB"]["50000"]["gini"]["p_nb"] = 1.5

    muts = [
        ("M1_bad_sha", m1, base_fold, base_oof, base_mm, base_pw),
        ("M2_missing_fold", base_meta, m2, base_oof, base_mm, base_pw),
        ("M3_corr_gini_drift", base_meta, m3, base_oof, base_mm, base_pw),
        ("M4_nan_deviance", base_meta, m4, base_oof, base_mm, base_pw),
        ("M5_bad_oof_count", base_meta, base_fold, m5, base_mm, base_pw),
        ("M6_forged_oof_gini", base_meta, base_fold, m6, base_mm, base_pw),
        ("M7_empty_minimax", base_meta, base_fold, base_oof, m7_mm, base_pw),
        ("M8_truncated_oof_rows", base_meta, base_fold, m8, base_mm, base_pw),
        ("M9_missing_oof_cap", base_meta, base_fold, m9, base_mm, base_pw),
        ("M10_flat_oof_gini", base_meta, base_fold, m10, base_mm, base_pw),
        ("M11_missing_nested_keys", base_meta, base_fold, base_oof, base_mm, m11_pw),
        ("M12_duplicate_oof_swap", base_meta, base_fold, m12, base_mm, base_pw),
        ("M13_invalid_pairwise_pval", base_meta, base_fold, base_oof, base_mm, m13_pw),
    ]
    caught = 0
    for name, mm, ff, oo, minm, pww in muts:
        errs = validate_outputs(mm, ff, oo, minm, pww, smoke=False)
        if errs:
            caught += 1
        else:
            raise AssertionError(f"Mutation {name} escaped verifier!")
    print(f"G2 SELF-TEST PASS: {caught}/{len(muts)} forged mutations rejected.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, help="Output directory to verify")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        run_self_test()
    if a.dir:
        meta = json.loads((a.dir / "meta.json").read_text(encoding="utf-8"))
        fold_df = pd.read_csv(a.dir / "fold_results.csv", dtype={"cap": str})
        if a.smoke:
            errs = validate_outputs(meta, fold_df, smoke=True, out_dir=a.dir)
        else:
            oof_df = pd.read_csv(a.dir / "oof_results.csv", dtype={"cap": str})
            mm = json.loads((a.dir / "minimax_gini.json").read_text(encoding="utf-8"))
            pw = json.loads((a.dir / "pairwise_tests.json").read_text(encoding="utf-8"))
            errs = validate_outputs(meta, fold_df, oof_df, mm, pw, smoke=False, out_dir=a.dir)
        if errs:
            print("VERIFY FAIL:", errs)
            raise SystemExit(1)
        print(f"VERIFY PASS: {a.dir} (smoke={a.smoke}, rows={len(fold_df)})")


if __name__ == "__main__":
    main()
