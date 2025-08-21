import pandas as pd
import matplotlib.pyplot as plt
from .scoring_model import reconstruct_scores, component_coherence
from .config import Cols, Paths

def cohort_monotonicity(df: pd.DataFrame, outputs_dir=Paths.FIGURES_DIR):
    work = df.copy()
    results = {}

    # check monotonicity for some numeric columns
    for col in ["total_deposit_all_time", "total_withdraw_all_time", "retained_liquidity"]:
        if col not in work.columns:
            continue
        work[f"{col}_decile"] = pd.qcut(work[col].rank(method="first"), 10, labels=False, duplicates="drop")
        grp = work.groupby(f"{col}_decile")[Cols.AGG_SCORE].median()
        results[col] = grp

        # plot
        plt.figure()
        grp.plot(marker="o")
        plt.title(f"{Cols.AGG_SCORE} vs {col} deciles")
        plt.xlabel("decile")
        plt.ylabel("median score")
        plt.tight_layout()
        plt.savefig(f"{outputs_dir}/monotonicity_{col}.png")
        plt.close()

    if results:
        return pd.DataFrame(results)
    return pd.DataFrame()

def reconstructability_report(df: pd.DataFrame, outputs_dir=Paths.OUTPUTS_DIR):
    recon = reconstruct_scores(df)
    recon.to_csv(f"{outputs_dir}/reconstructability.csv", index=False)
    return recon

def component_coherence_report(df: pd.DataFrame, outputs_dir=Paths.OUTPUTS_DIR):
    coh = component_coherence(df)
    if not coh.empty:
        coh.to_csv(f"{outputs_dir}/component_coherence.csv", index=False)
    return coh
