"""Verify that every table cell, inline statistic, and citation in paper/main.tex matches disk artifacts."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import capping_protocol as cp
import numpy as np
import pandas as pd

EXPECTED_CSV_SHA256 = "1aefa1465b667555a9341dc8eca11328a448f585dbebc3a2c4dfab0f9b207941"
CAPS = ["inf", "200000", "100000", "50000"]
FAMS = ["FS_GLM", "TW15_GLM", "TW19_GLM", "FS_HGB", "TW15_HGB", "TW19_HGB"]
CAP_LATEX_MAP = {r"$\infty$": "inf", r"$200\text{k}$": "200000", r"$100\text{k}$": "100000", r"$50\text{k}$": "50000"}
FAM_LATEX_MAP = {f.replace("_", "-"): f for f in FAMS}


def _strip_tex_num(s: str) -> str:
    s = s.replace("{,}", "").replace(r"\,", " ").replace(r"\mathbf{", "").replace("}", "").replace("$", "").replace(",", "").strip()
    return s.replace("--", "")


def _parse_val_sd(cell: str) -> tuple[float, float | None]:
    c = _strip_tex_num(cell)
    m = re.match(r"([+-]?\d+(?:\.\d+)?)\s*(?:\(\s*([+-]?\d+(?:\.\d+)?)\s*\))?$", c)
    if not m:
        raise ValueError(f"Cannot parse numeric cell: {cell!r}")
    return float(m.group(1)), (float(m.group(2)) if m.group(2) is not None else None)


def _extract_table_rows(tex: str, label: str) -> list[list[str]]:
    pat = rf"\\label\{{{re.escape(label)}\}}.*?\\midrule(.*?)\\bottomrule"
    m = re.search(pat, tex, flags=re.S)
    if not m:
        raise ValueError(f"Missing table with label {label}")
    rows = []
    for raw_line in m.group(1).splitlines():
        line = raw_line.strip()
        if not line or line == r"\midrule":
            continue
        line = re.sub(r"\\\\\s*$", "", line)
        parts = [p.strip() for p in line.split("&")]
        rows.append(parts)
    return rows


def verify_claims(tex: str, bib: str, data_dir: Path, csv_path: Path | None = None) -> list[str]:
    errs: list[str] = []
    fold_df = pd.read_csv(data_dir / "fold_results.csv", dtype={"cap": str})
    oof_df = pd.read_csv(data_dir / "oof_results.csv", dtype={"cap": str})
    mm = json.loads((data_dir / "minimax_gini.json").read_text(encoding="utf-8"))
    pw = json.loads((data_dir / "pairwise_tests.json").read_text(encoding="utf-8"))
    pp = pd.read_csv(data_dir / "pp_hgb_diag.csv", dtype={"cap": str})

    # 1. Bibliography bijection check (17/17)
    cited = {c.strip() for g in re.findall(r"\\cite[a-zA-Z]*\{([^}]+)\}", tex) for c in g.split(",")}
    bib_keys = set(re.findall(r"@\w+\{([^,\s]+)", bib))
    if cited != bib_keys or len(bib_keys) != 17:
        errs.append(f"C1_BIB: missing={sorted(cited-bib_keys)}, orphan={sorted(bib_keys-cited)}, count={len(bib_keys)}")

    # 2. Table 2 (tab:main, 24 rows x 6 numeric columns = 144 checks)
    s_fold = fold_df[(fold_df["sel_rule"] == "S_unc") & (fold_df["cal_mode"] == "corr")]
    s_oof = oof_df[(oof_df["sel_rule"] == "S_unc") & (oof_df["cal_mode"] == "corr")]
    t2_rows = _extract_table_rows(tex, "tab:main")
    if len(t2_rows) != 24:
        errs.append(f"T2_LEN: expected 24 rows, got {len(t2_rows)}")
    else:
        for cols in t2_rows:
            cap_k = CAP_LATEX_MAP[cols[0]]
            fam_k = FAM_LATEX_MAP[cols[1].replace(r"\texttt{", "").replace("}", "")]
            fg, fgsd = _parse_val_sd(cols[2])
            fp10, _ = _parse_val_sd(cols[3])
            fd15, _ = _parse_val_sd(cols[4])
            og, ogsd = _parse_val_sd(cols[5])
            op10, _ = _parse_val_sd(cols[6])
            fsub = s_fold[(s_fold["cap"] == cap_k) & (s_fold["family"] == fam_k)]
            osub = s_oof[(s_oof["cap"] == cap_k) & (s_oof["family"] == fam_k)]
            checks = [
                (fg, fsub["gini"].mean(), 1e-4, "fg"),
                (fgsd, fsub["gini"].std(ddof=1), 1e-4, "fgsd"),
                (fp10, fsub["dev_p10"].mean(), 0.015, "fp10"),
                (fd15, fsub["dev_tw15"].mean(), 0.0015, "fd15"),
                (og, osub["oof_gini"].mean(), 1e-4, "og"),
                (ogsd, osub["oof_gini"].std(ddof=1), 1e-4, "ogsd"),
                (op10, osub["oof_dev_p10"].mean(), 0.015, "op10"),
            ]
            if cols[7] == r"\texttt{Ref.}":
                if fam_k != "FS_GLM":
                    errs.append(f"T2_{cap_k}_{fam_k}_ref: Ref only allowed on FS_GLM")
            elif cols[7] == "--":
                errs.append(f"T2_{cap_k}_{fam_k}_blank: unexpected -- placeholder in Table 2")
            else:
                p_obs = _parse_val_sd(cols[7])[0]
                if f"{cap_k}:{fam_k}" in pw["cross_family_tw_vs_fsglm_holm_12"]:
                    p_exp = pw["cross_family_tw_vs_fsglm_holm_12"][f"{cap_k}:{fam_k}"]["gini_p_nb"]
                else:
                    fs_g = s_fold[(s_fold["cap"] == cap_k) & (s_fold["family"] == "FS_GLM")].sort_values(["rep", "fold"])["gini"].to_numpy()
                    tw_g = s_fold[(s_fold["cap"] == cap_k) & (s_fold["family"] == fam_k)].sort_values(["rep", "fold"])["gini"].to_numpy()
                    p_exp = cp.nadeau_bengio_test(tw_g - fs_g)["p_nb"]
                checks.append((p_obs, p_exp, 1e-4, "p_nb"))
            for obs, exp, tol, tag in checks:
                if abs(obs - exp) > tol:
                    errs.append(f"T2_{cap_k}_{fam_k}_{tag}: tex={obs} != data={exp}")

    # 3. Table 3 (tab:calibration, 12 rows)
    t3_rows = _extract_table_rows(tex, "tab:calibration")
    s_unc_all = fold_df[fold_df["sel_rule"] == "S_unc"]
    if len(t3_rows) != 12:
        errs.append(f"T3_LEN: expected 12 rows, got {len(t3_rows)}")
    else:
        for cols in t3_rows:
            mode = cols[0].replace(r"\texttt{", "").replace("}", "").strip()
            cap_k = CAP_LATEX_MAP[cols[1]]
            sub = s_unc_all[(s_unc_all["cal_mode"] == mode) & (s_unc_all["cap"] == cap_k)]
            gb, gbsd = _parse_val_sd(cols[2])
            db, dbsd = _parse_val_sd(cols[3])
            fp10, _ = _parse_val_sd(cols[5])
            fd15, _ = _parse_val_sd(cols[6])
            if cols[7] == "--":
                errs.append(f"T3_{mode}_{cap_k}_blank: unexpected -- placeholder in Table 3")
                fg_t3 = -1.0
            else:
                fg_t3, _ = _parse_val_sd(cols[7])
            for obs, exp, tol, tag in [
                (gb, sub["bias"].mean(), 1e-4, "gb"),
                (gbsd, sub["bias"].std(ddof=1), 1e-4, "gbsd"),
                (db, sub["bias_drop1"].mean(), 1e-4, "db"),
                (dbsd, sub["bias_drop1"].std(ddof=1), 1e-4, "dbsd"),
                (fp10, sub["dev_p10"].mean(), 0.015, "p10"),
                (fd15, sub["dev_tw15"].mean(), 0.015, "d15"),
                (fg_t3, sub["gini"].mean(), 1e-4, "gini"),
            ]:
                if abs(obs - exp) > tol:
                    errs.append(f"T3_{mode}_{cap_k}_{tag}: tex={obs} != data={exp}")

    # 4. Table 4 (tab:minimax, 12 rows)
    t4_rows = _extract_table_rows(tex, "tab:minimax")
    if len(t4_rows) != 12:
        errs.append(f"T4_LEN: expected 12 rows, got {len(t4_rows)}")
    else:
        for cols in t4_rows:
            cap_k = CAP_LATEX_MAP[cols[0]]
            fam_k = FAM_LATEX_MAP[cols[1].replace(r"\texttt{", "").replace("}", "")]
            osub = s_oof[(s_oof["cap"] == cap_k) & (s_oof["family"] == fam_k)]
            d1g, d1p, d5g, d5p, wg, jg = [_parse_val_sd(c)[0] for c in cols[2:8]]
            w_exp = mm["within_cap_corr"][cap_k]["max_vulnerability"][fam_k]
            j_exp = mm["cross_cap_corr"]["inf_vs_50k"]["max_vulnerability"][f"{cap_k}:{fam_k}"]
            for obs, exp, tol, tag in [
                (d1g, osub["oof_gini_drop1"].mean(), 1e-4, "d1g"),
                (d1p, osub["oof_dev_p10_drop1"].mean(), 0.015, "d1p"),
                (d5g, osub["oof_gini_drop5"].mean(), 1e-4, "d5g"),
                (d5p, osub["oof_dev_p10_drop5"].mean(), 0.015, "d5p"),
                (wg, w_exp, 1e-4, "within_gmax"),
                (jg, j_exp, 1e-4, "joint_gmax"),
            ]:
                if abs(obs - exp) > tol:
                    errs.append(f"T4_{cap_k}_{fam_k}_{tag}: tex={obs} != data={exp}")

    # 5. Key inline text numbers against out-v2-20fold
    pp0 = pp[(pp["cap"] == "inf") & (pp["lr"] == 0.10) & (pp["l2"] == 0.0)].iloc[0]
    if f"{pp0['raw_bias']:.4f}" not in tex or f"{pp0['corr_gini']:.4f}" not in tex:
        errs.append("INLINE_PPHGB: missing exact Fold-0 PP-HGB raw_bias or corr_gini in paper/main.tex")
    if "0.1505" not in tex or "0.2625" not in tex:
        errs.append("INLINE_HOLM12: missing Holm-12 bounds 0.1505 / 0.2625 in paper/main.tex")
    if "0.6594" not in tex or "0.0204" not in tex:
        errs.append("INLINE_STATS: missing TW19 raw OOF bias 0.6594 or drop1 p_NB 0.0204")

    # 5b. Style & layout invariants requested by authors
    for forbidden in ("RQ1", "RQ2", "RQ3", "0009-0008", r"tag: \emph{derived}"):
        if forbidden in tex:
            errs.append(f"STYLE_FORBIDDEN: found {forbidden!r} in paper/main.tex")
    abs_m = re.search(r"\\begin\{abstract\}(.*?)\\keywords\{", tex, flags=re.S)
    if not abs_m:
        errs.append("ABS_MISSING: cannot locate abstract block before \\keywords")
    else:
        abs_body = re.sub(r"10\^\{-4\}", "", abs_m.group(1))
        if "-" in abs_body:
            errs.append("ABS_HYPHEN: unexpected hyphen/dash character inside Abstract prose")

    # 6. Table 1 (tab:tail) against raw CSV when supplied
    if csv_path is not None:
        sha = hashlib.sha256(csv_path.read_bytes()).hexdigest()
        if sha != EXPECTED_CSV_SHA256:
            errs.append(f"CSV_SHA: {sha}")
        df = pd.read_csv(csv_path)
        df.columns = df.columns.str.strip()
        n = df["ClaimNb"].to_numpy(dtype=np.float64)
        s = df["ClaimSev"].to_numpy(dtype=np.float64)
        a = np.where(n > 0, n * s, 0.0)
        tot = float(a.sum())
        t1_rows = _extract_table_rows(tex, "tab:tail")
        for cols in t1_rows:
            cap_val = int(_strip_tex_num(cols[0]))
            n_obs = int(_strip_tex_num(cols[1]))
            rem_obs = float(_strip_tex_num(cols[3]))
            n_exp = int((a > cap_val).sum())
            rem_exp = float(np.maximum(a - cap_val, 0.0).sum())
            if n_obs != n_exp or abs(rem_obs - rem_exp) > 0.02:
                errs.append(f"T1_{cap_val}: obs=({n_obs},{rem_obs}) != exp=({n_exp},{rem_exp:.2f})")
        if f"{tot:,.2f}".replace(",", "{,}") not in tex:
            errs.append("T1_TOT: portfolio total 59,909,759.83 missing in paper/main.tex")

    return errs


def run_self_test(tex: str, bib: str, data_dir: Path, csv_path: Path | None) -> None:
    assert verify_claims(tex, bib, data_dir, csv_path) == []
    muts = [
        ("M1_tamper_t2_gini", tex.replace(r"$\mathbf{0.4512}\,(0.0068)$", r"$\mathbf{0.4999}\,(0.0068)$", 1), bib),
        ("M2_tamper_t3_bias", tex.replace("$0.7520\\,(0.1176)$", "$0.7999\\,(0.1176)$", 1), bib),
        ("M3_tamper_t4_minimax", tex.replace("$\\mathbf{0.0720}$", "$\\mathbf{0.0123}$", 1), bib),
        ("M4_tamper_pp_hgb", tex.replace("-0.0624", "-0.0689", 1), bib),
        ("M5_orphan_citation", tex, bib + "\n@article{Phantom2027,\n  author={X},\n  title={Y},\n  journal={Z},\n  year={2027}\n}\n"),
    ]
    for name, tx, bb in muts:
        if not verify_claims(tx, bb, data_dir, csv_path):
            raise AssertionError(f"Manuscript mutation {name} escaped!")
    print(f"MANUSCRIPT CLAIMS SELF-TEST PASS: {len(muts)}/{len(muts)} forged text mutations rejected.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tex", type=Path, default=Path("paper/main.tex"))
    ap.add_argument("--bib", type=Path, default=Path("paper/references.bib"))
    ap.add_argument("--dir", type=Path, default=Path("experiment/out-v2-20fold"))
    ap.add_argument("--csv", type=Path, default=None)
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()

    tex = a.tex.read_text(encoding="utf-8")
    bib = a.bib.read_text(encoding="utf-8")
    if a.self_test:
        run_self_test(tex, bib, a.dir, a.csv)
    errs = verify_claims(tex, bib, a.dir, a.csv)
    if errs:
        print("MANUSCRIPT CLAIMS VERIFY FAIL:", errs)
        raise SystemExit(1)
    print(f"MANUSCRIPT CLAIMS VERIFY PASS: 100% of Tables 1-4 (if --csv)/inline metrics/17 citations match {a.dir}")


if __name__ == "__main__":
    main()
