import os
import glob
import argparse
import pandas as pd
import matplotlib.pyplot as plt

from src.data_loader import load_csv
from src.preprocessing import clean_dataframe
from src.analysis import cohort_monotonicity, reconstructability_report, component_coherence_report
from src.category_audit import audit_category_breakdowns
from src.outliers import write_anomalies
from src.config import Paths
from src.report_generator import generate_report

# Directory for saving plots
PLOTS_DIR = os.path.join(Paths.OUTPUTS_DIR, "plots")

def ensure_dirs():
    """Ensure outputs/ and plots/ directories exist"""
    os.makedirs(Paths.OUTPUTS_DIR, exist_ok=True)
    os.makedirs(PLOTS_DIR, exist_ok=True)

def generate_plots():
    """Generate plots from output CSVs for report"""
    # 1. Reconstruction Error Distribution
    recon_file = os.path.join(Paths.OUTPUTS_DIR, "reconstructability.csv")
    if os.path.exists(recon_file):
        recon = pd.read_csv(recon_file)
        if "error" in recon.columns:
            plt.figure()
            recon["error"].hist(bins=50)
            plt.xlabel("Reconstruction Error")
            plt.ylabel("Frequency")
            plt.title("Reconstruction Error Distribution")
            plt.savefig(os.path.join(PLOTS_DIR, "reconstruction_error_hist.png"))
            plt.close()

    # 2. Category Audit Differences
    cat_file = os.path.join(Paths.OUTPUTS_DIR, "category_audit.csv")
    if os.path.exists(cat_file):
        cat = pd.read_csv(cat_file)
        if "abs_diff" in cat.columns:
            plt.figure()
            cat["abs_diff"].hist(bins=50)
            plt.xlabel("Absolute Difference (Category vs Aggregated)")
            plt.ylabel("Frequency")
            plt.title("Category Sum Differences")
            plt.savefig(os.path.join(PLOTS_DIR, "category_diff_hist.png"))
            plt.close()

    # 3. Anomalies Breakdown
    ano_file = os.path.join(Paths.OUTPUTS_DIR, "anomalies.csv")
    if os.path.exists(ano_file):
        ano = pd.read_csv(ano_file)
        if "reason" in ano.columns:
            plt.figure()
            ano["reason"].value_counts().plot(kind="bar")
            plt.xlabel("Anomaly Reason")
            plt.ylabel("Count")
            plt.title("Anomalies by Type")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            plt.savefig(os.path.join(PLOTS_DIR, "anomalies_by_reason.png"))
            plt.close()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--csv', type=str, help="Path to dataset (optional)")
    args = parser.parse_args()

    csv_path = args.csv

    # if user didn’t give a path, look in data/ folder
    if not csv_path:
        data_dir = os.path.join(os.path.dirname(__file__), "data")
        files = glob.glob(os.path.join(data_dir, "*.csv"))
        if not files:
            raise FileNotFoundError("No csv found in data/. Put your file there.")
        if len(files) > 1:
            raise FileNotFoundError("More than one csv in data/. Please specify with --csv")
        csv_path = files[0]
        print(f"Using file: {csv_path}")

    ensure_dirs()

    # Load and clean dataset
    df = load_csv(csv_path)
    df = clean_dataframe(df)

    # Run analyses
    reconstructability_report(df)
    component_coherence_report(df)

    cohorts = cohort_monotonicity(df)
    if not cohorts.empty:
        cohorts.to_csv(f"{Paths.OUTPUTS_DIR}/cohorts.csv", index=True)

    cat = audit_category_breakdowns(df)
    if not cat.empty:
        cat.to_csv(f"{Paths.OUTPUTS_DIR}/category_audit.csv", index=False)

    write_anomalies(df)

    # Generate plots and report
    print("Generating plots...")
    generate_plots()

    print("Generating report...")
    generate_report()

    print("\n Done. See outputs/ folder for:")
    print("   - CSVs (intermediate analysis results)")
    print("   - plots/ (PNG visualizations)")
    print("   - report.md (final markdown report)")

if __name__ == "__main__":
    main()
