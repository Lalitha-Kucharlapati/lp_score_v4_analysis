import os
import pandas as pd
import matplotlib.pyplot as plt
from .config import Paths


def generate_report():
    os.makedirs(Paths.OUTPUTS_DIR, exist_ok=True)
    os.makedirs(Paths.FIGURES_DIR, exist_ok=True)

    report_lines = ["# Validation & Analysis Report", ""]

    #Executive Summary
    report_lines.append("## Executive Summary")
    dataset_overview = {}
    try:
        dataset_path = f"{Paths.OUTPUTS_DIR}/input_dataset.csv"
        if os.path.exists(dataset_path):
            df = pd.read_csv(dataset_path)
            dataset_overview["rows"] = len(df)
            dataset_overview["wallets"] = df["wallet_id"].nunique() if "wallet_id" in df.columns else None
            dataset_overview["categories"] = len([c for c in df.columns if c.startswith("lp_category_breakdown.")])
            dataset_overview["pools"] = len([c for c in df.columns if c.startswith("lp_scores.")])

            report_lines.append(f"- Total rows: **{dataset_overview['rows']}**")
            if dataset_overview["wallets"]:
                report_lines.append(f"- Unique wallets: **{dataset_overview['wallets']}**")
            report_lines.append(f"- Categories: **{dataset_overview['categories']}**, Pools: **{dataset_overview['pools']}**")
    except Exception:
        report_lines.append("- Could not load dataset overview.")

    if os.path.exists(Paths.ANOMALIES_CSV):
        ano = pd.read_csv(Paths.ANOMALIES_CSV)
        if not ano.empty and "reason" in ano.columns:
            top_reasons = ano["reason"].value_counts().head(3)
            report_lines.append("### Top anomaly reasons:")
            for r, c in top_reasons.items():
                report_lines.append(f"- {r}: **{c} cases**")
        else:
            report_lines.append("- No anomalies detected.")
    report_lines.append("")

    #Reconstructability
    report_lines.append("## Reconstructability Check Results")
    recon_file = f"{Paths.OUTPUTS_DIR}/reconstructability.csv"
    if os.path.exists(recon_file):
        recon = pd.read_csv(recon_file)
        if "error" in recon.columns:
            mean_err = recon["error"].mean()
            max_err = recon["error"].max()
            report_lines.append(f"- Mean error: **{mean_err:.6f}**")
            report_lines.append(f"- Max error: **{max_err:.6f}**")

            plt.figure()
            recon["error"].hist(bins=30)
            plt.title("Reconstruction Error Distribution")
            plt.xlabel("Error")
            plt.ylabel("Count")
            fig_path = f"{Paths.FIGURES_DIR}/recon_error_hist.png"
            plt.savefig(fig_path)
            plt.close()
            report_lines.append(f"![Reconstruction Error Histogram]({fig_path})")
    else:
        report_lines.append("No reconstructability results found.")
    report_lines.append("")

    #Formula Plausibility
    report_lines.append("## Formula Plausibility")
    if os.path.exists(recon_file):
        if "error" in recon.columns:
            mean_err = recon["error"].mean()
            if mean_err < 1e-6:
                report_lines.append(
                    "- The aggregated LP score is **exactly reconstructable** as a sum of categories."
                )
            elif mean_err < 0.05:
                report_lines.append(
                    "- Likely a **weighted sum of categories**, with minor noise or rounding."
                )
            else:
                report_lines.append(
                    "- Formula cannot be uniquely inferred. Error suggests **hidden weights, caps, or non-linear adjustments**."
                )
    else:
        report_lines.append("No reconstructability data → cannot infer formula.")
    report_lines.append("")

    #Category Breakdown Audit 
    report_lines.append("## Category Breakdown Audit")
    cat_file = f"{Paths.OUTPUTS_DIR}/category_audit.csv"
    if os.path.exists(cat_file):
        cat = pd.read_csv(cat_file)
        mismatches = (cat["diff"].abs() > 1.0).sum()
        report_lines.append(f"- Rows with mismatched category sums (>1 abs diff): **{mismatches}**")
        report_lines.append(f"- % mismatch: **{100*mismatches/len(cat):.2f}%**")

        if "diff" in cat.columns:
            plt.figure()
            cat["diff"].hist(bins=30)
            plt.title("Category Sum Differences")
            plt.xlabel("Difference")
            plt.ylabel("Count")
            fig_path = f"{Paths.FIGURES_DIR}/category_diff_hist.png"
            plt.savefig(fig_path)
            plt.close()
            report_lines.append(f"![Category Diff Histogram]({fig_path})")
    else:
        report_lines.append("No category audit file found.")
    report_lines.append("")

    #Component Coherence
    report_lines.append("## Component Coherence Findings")
    coh_file = f"{Paths.OUTPUTS_DIR}/component_coherence.csv"
    if os.path.exists(coh_file):
        coh = pd.read_csv(coh_file)
        report_lines.append(f"- Coherence checks run: **{len(coh)} rows**")
        if "residual" in coh.columns:
            report_lines.append(f"- Mean residual: **{coh['residual'].mean():.4f}**")

        # Component attribution (mean contribution per component across pools)
        comp_cols = [c for c in coh.columns if c.endswith("_score")]
        if comp_cols:
            mean_contrib = coh[comp_cols].mean().sort_values(ascending=False)
            plt.figure()
            mean_contrib.plot(kind="bar")
            plt.title("Average Component Contributions")
            plt.ylabel("Mean Score")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            fig_path = f"{Paths.FIGURES_DIR}/component_contributions.png"
            plt.savefig(fig_path)
            plt.close()
            report_lines.append(f"![Average Component Contributions]({fig_path})")
    else:
        report_lines.append("No component coherence file found.")
    report_lines.append("")

    #Cohort Monotonicity 
    report_lines.append("## Cohort Monotonicity")
    cohort_file = f"{Paths.OUTPUTS_DIR}/cohorts.csv"
    if os.path.exists(cohort_file):
        cohorts = pd.read_csv(cohort_file)
        if not cohorts.empty:
            report_lines.append("Sample cohort results:")
            report_lines.append(cohorts.head(5).to_markdown(index=False))

            if "cohort" in cohorts.columns and "mean_score" in cohorts.columns:
                plt.figure()
                cohorts.groupby("cohort")["mean_score"].mean().plot(marker="o")
                plt.title("Cohort Mean Score Trend")
                plt.xlabel("Cohort")
                plt.ylabel("Mean Score")
                fig_path = f"{Paths.FIGURES_DIR}/cohort_mean_score.png"
                plt.savefig(fig_path)
                plt.close()
                report_lines.append(f"![Cohort Mean Score Trend]({fig_path})")
        else:
            report_lines.append("No cohort monotonicity violations found.")
    else:
        report_lines.append("No cohort file found.")
    report_lines.append("")

    #Representative Anomalies 
    report_lines.append("## Representative Anomalies")
    if os.path.exists(Paths.ANOMALIES_CSV):
        ano = pd.read_csv(Paths.ANOMALIES_CSV)
        report_lines.append(f"- Total anomalies: **{len(ano)}**")
        report_lines.append("")
        report_lines.append("### Sample anomalies (top 10):")
        report_lines.append(ano.head(10).to_markdown(index=False))

        if "reason" in ano.columns:
            plt.figure()
            ano["reason"].value_counts().plot(kind="bar")
            plt.title("Anomalies by Reason")
            plt.xlabel("Reason")
            plt.ylabel("Count")
            fig_path = f"{Paths.FIGURES_DIR}/anomalies_by_reason.png"
            plt.savefig(fig_path)
            plt.close()
            report_lines.append(f"![Anomalies by Reason]({fig_path})")
    else:
        report_lines.append("No anomalies file found.")
    report_lines.append("")

    #Assumptions & Open Questions 
    report_lines.append("## Assumptions & Open Questions")
    report_lines.append("- Thresholds for anomalies are fixed (e.g., abs>5, rel>0.15). Are these appropriate?")
    report_lines.append("- Some categories/pools may be missing in input, leading to empty outputs.")
    report_lines.append("- Formula may involve hidden weights or caps not visible in dataset.")
    report_lines.append("- Further validation could include time-based consistency checks.")
    report_lines.append("")

    # Deliverables Checklist 
    report_lines.append("## Deliverables Checklist")
    report_lines.append("- Executive summary (top facts/anomalies)")
    report_lines.append("- Dataset overview")
    report_lines.append("- Reconstructability check results")
    report_lines.append("- Formula plausibility explanation")
    report_lines.append("- Category breakdown audit")
    report_lines.append("- Component coherence findings (+ attribution plot)")
    report_lines.append("- Cohort monotonicity results (+ trend plot)")
    report_lines.append("- Representative anomalies")
    report_lines.append("- Assumptions & open questions")
    report_lines.append("")

    # Write final report.md
    out_path = f"{Paths.OUTPUTS_DIR}/report.md"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    print(f"[report_generator] Report written to {out_path}")
