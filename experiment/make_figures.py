"""Generate publication-grade vector PDF figures from experiment/out-v2-20fold/."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CAP_ORDER = ["inf", "200000", "100000", "50000"]
CAP_LABELS = ["Uncapped", "200k", "100k", "50k"]
FAM_ORDER = ["FS_GLM", "TW15_GLM", "TW19_GLM", "FS_HGB", "TW15_HGB", "TW19_HGB"]
FAM_STYLE = {
    "FS_GLM":   {"label": "FS-GLM",   "color": "#4c566a", "ls": "--", "marker": "s"},
    "TW15_GLM": {"label": "TW1.5-GLM","color": "#88a0b8", "ls": ":",  "marker": "^"},
    "TW19_GLM": {"label": "TW1.9-GLM","color": "#b0bec5", "ls": "-.", "marker": "v"},
    "FS_HGB":   {"label": "FS-HGB",   "color": "#0072b2", "ls": "-",  "marker": "o"},
    "TW15_HGB": {"label": "TW1.5-HGB","color": "#d55e00", "ls": "-",  "marker": "D"},
    "TW19_HGB": {"label": "TW19-HGB", "color": "#e69f00", "ls": "-",  "marker": "P"},
}
FAM_STYLE["TW19_HGB"]["label"] = "TW1.9-HGB"


def make_crossover_figure(oof_df: pd.DataFrame, out_path: Path) -> None:
    sub = oof_df[(oof_df["sel_rule"] == "S_unc") & (oof_df["cal_mode"] == "corr")].copy()
    x = np.arange(len(CAP_ORDER))

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.8), dpi=300)
    plt.subplots_adjust(wspace=0.28, bottom=0.22, top=0.86, left=0.08, right=0.98)

    for fam in FAM_ORDER:
        st = FAM_STYLE[fam]
        means_g, sds_g, means_d, sds_d = [], [], [], []
        for c in CAP_ORDER:
            g = sub[(sub["family"] == fam) & (sub["cap"] == c)]["oof_gini"].to_numpy()
            d = sub[(sub["family"] == fam) & (sub["cap"] == c)]["oof_dev_p10"].to_numpy()
            means_g.append(np.mean(g))
            sds_g.append(np.std(g, ddof=1))
            means_d.append(np.mean(d))
            sds_d.append(np.std(d, ddof=1))
        lw = 2.0 if fam in ("FS_HGB", "TW15_HGB", "TW19_HGB", "FS_GLM", "TW15_GLM") else 1.4
        axes[0].errorbar(
            x, means_g, yerr=sds_g, capsize=2.5,
            label=st["label"], color=st["color"], linestyle=st["ls"], marker=st["marker"],
            linewidth=lw, markersize=5,
        )
        axes[1].errorbar(
            x, means_d, yerr=sds_d, capsize=2.5,
            label=st["label"], color=st["color"], linestyle=st["ls"], marker=st["marker"],
            linewidth=lw, markersize=5,
        )

    axes[0].set_title("(a) OOF Discrimination on Uncapped Portfolio (Gini ↑)", fontsize=9.2, fontweight="bold")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(CAP_LABELS, fontsize=8.5)
    axes[0].set_xlabel("Training Loss Cap c", fontsize=8.5)
    axes[0].set_ylabel("4-Rep OOF Lorenz Gini (± SD)", fontsize=8.5)
    axes[0].grid(axis="y", alpha=0.25)

    axes[1].set_title("(b) OOF Proper Loss on Uncapped Portfolio (Poisson Dev ↓)", fontsize=9.2, fontweight="bold")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(CAP_LABELS, fontsize=8.5)
    axes[1].set_xlabel("Training Loss Cap c", fontsize=8.5)
    axes[1].set_ylabel("4-Rep OOF Mean Poisson Deviance (± SD)", fontsize=8.5)
    axes[1].grid(axis="y", alpha=0.25)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=6, frameon=False, fontsize=8, bbox_to_anchor=(0.53, 0.01))
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def make_bias_and_minimax_figure(fold_df: pd.DataFrame, minimax: dict, out_path: Path) -> None:
    sub = fold_df[fold_df["sel_rule"] == "S_unc"].copy()
    fig, axes = plt.subplots(1, 2, figsize=(9.8, 4.0), dpi=300)
    plt.subplots_adjust(wspace=0.36, bottom=0.18, top=0.88, left=0.08, right=0.98)

    # Panel (a): Aggregate test bias across 20 folds for FS_HGB and TW15_HGB under raw vs corr vs auto
    ax = axes[0]
    caps_x = np.arange(len(CAP_ORDER))
    offsets = {"raw": -0.22, "corr": 0.0, "auto": 0.22}
    colors = {"raw": "#c0392b", "corr": "#0072b2", "auto": "#009e73"}
    labels_cal = {"raw": "Uncalibrated (raw)", "corr": "Dev Balance (corr)", "auto": "Isotonic Auto (auto)"}
    for cal in ("raw", "corr", "auto"):
        data_groups = [
            sub[(sub["cap"] == c) & (sub["cal_mode"] == cal) & (sub["family"].isin(["FS_HGB", "TW15_HGB"]))]["bias"].to_numpy()
            for c in CAP_ORDER
        ]
        bp = ax.boxplot(
            data_groups,
            positions=caps_x + offsets[cal],
            widths=0.18,
            patch_artist=True,
            showfliers=True,
            flierprops={"marker": "o", "markersize": 2.8, "alpha": 0.6},
            medianprops={"color": "black", "linewidth": 1.1},
        )
        for patch in bp["boxes"]:
            patch.set_facecolor(colors[cal])
            patch.set_alpha(0.65)
        ax.plot([], [], color=colors[cal], linewidth=6, alpha=0.65, label=labels_cal[cal])

    ax.axhline(1.0, color="black", linestyle="--", linewidth=1.0, label="Perfect balance (1.0)")
    ax.set_xticks(caps_x)
    ax.set_xticklabels(CAP_LABELS, fontsize=8.5)
    ax.set_ylim(0.48, 1.84)
    ax.set_xlabel("Training Loss Cap c", fontsize=8.5)
    ax.set_ylabel("Predicted / Observed Portfolio Loss", fontsize=8.5)
    ax.set_title("(a) Portfolio Calibration & Tail Dispersion (20 folds)", fontsize=9.2, fontweight="bold")
    ax.legend(loc="upper center", ncol=2, fontsize=7.0, frameon=True, framealpha=0.92)
    ax.grid(axis="y", alpha=0.25)

    # Panel (b): Joint 12-tariff Minimax Adverse-Selection Vulnerability G_max(B)
    ax2 = axes[1]
    vuln = minimax["cross_cap_corr"]["inf_vs_50k"]["max_vulnerability"]
    items = sorted(vuln.items(), key=lambda kv: kv[1])
    y_pos = np.arange(len(items))
    lbls = [k.replace("inf:", "Uncapped ").replace("50000:", "Cap-50k ").replace("_", "-") for k, _ in items]
    vals = [v for _, v in items]
    bar_colors = ["#0072b2" if k.startswith("inf:") else "#d55e00" for k, _ in items]
    ax2.barh(y_pos, vals, color=bar_colors, alpha=0.82, height=0.68)
    for yp, val in zip(y_pos, vals):
        ax2.text(val + 0.004, yp, f"{val:.3f}", va="center", fontsize=7.3)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(lbls, fontsize=7.5)
    ax2.set_xlim(0.0, max(vals) * 1.18)
    ax2.set_xlabel("Max Two-Way Ordered Gini Vulnerability ↓", fontsize=8.5)
    ax2.set_title("(b) Joint Minimax Vulnerability (4-Rep OOF Mean)", fontsize=9.2, fontweight="bold")
    ax2.grid(axis="x", alpha=0.25)

    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", type=Path, default=Path("experiment/out-v2-20fold"))
    ap.add_argument("--out-fig-dir", type=Path, default=Path("paper/figures"))
    args = ap.parse_args()
    args.out_fig_dir.mkdir(parents=True, exist_ok=True)
    fold_df = pd.read_csv(args.dir / "fold_results.csv", dtype={"cap": str})
    oof_df = pd.read_csv(args.dir / "oof_results.csv", dtype={"cap": str})
    minimax = json.loads((args.dir / "minimax_gini.json").read_text(encoding="utf-8"))
    make_crossover_figure(oof_df, args.out_fig_dir / "fig_capping_crossover.pdf")
    make_bias_and_minimax_figure(fold_df, minimax, args.out_fig_dir / "fig_bias_and_minimax.pdf")
    print("FIGURES GENERATED:", list(args.out_fig_dir.glob("*.pdf")))


if __name__ == "__main__":
    main()
