import re
import numpy as np
import pandas as pd
from .config import Cols, Paths

def _pool_id_from_col(col: str) -> str:
    m = re.search(r"lp_scores\.([^.]+)\.", col)
    return m.group(1) if m else ""

def write_anomalies(
    df: pd.DataFrame,
    path: str = Paths.ANOMALIES_CSV,
    cat_abs_th: float = 5.0,
    cat_rel_th: float = 0.05,
    comp_abs_th: float = 2.0,
    comp_rel_th: float = 0.10,
    recon_abs_th: float = 5.0,
    recon_rel_th: float = 0.15,
):
    rows = []
    agg = Cols.AGG_SCORE if Cols.AGG_SCORE in df.columns else None
    wallet_col = Cols.WALLET_ID if Cols.WALLET_ID in df.columns else (df.columns[0] if len(df.columns) else None)

    #category vs aggregated
    cat_cols = [c for c in df.columns if c.startswith(Cols.CATEGORY_PREFIX)]
    if agg and cat_cols:
        cat_sum = df[cat_cols].sum(axis=1, skipna=True)
        abs_gap = (cat_sum - df[agg]).abs()
        with np.errstate(divide="ignore", invalid="ignore"):
            rel_gap = abs_gap / df[agg].replace(0, np.nan)
        for i in df.index:
            a, r = abs_gap.iloc[i], (rel_gap.iloc[i] if pd.notnull(rel_gap.iloc[i]) else 0.0)
            if (pd.notnull(a) and a > cat_abs_th) or (pd.notnull(r) and r > cat_rel_th):
                rows.append({
                    "wallet_id": df.loc[i, wallet_col] if wallet_col in df.columns else "",
                    "pool_id": "",
                    "reason": "category_sum_mismatch",
                    "metric": "abs(category_sum - aggregated)",
                    "value": float(a) if pd.notnull(a) else "",
                    "threshold": f"abs>{cat_abs_th} or rel>{cat_rel_th}"
                })

    #component coherence per pool
    totals = [c for c in df.columns if c.endswith(".score_breakdown.total_score")]
    comps = [c for c in df.columns if ".score_breakdown." in c and c.endswith("_score") and not c.endswith("total_score")]
    if totals and comps:
        for t in totals:
            pid = _pool_id_from_col(t)
            pcomps = [c for c in comps if f"lp_scores.{pid}.score_breakdown." in c]
            if not pcomps:
                continue
            sum_comps = df[pcomps].sum(axis=1, skipna=True)
            abs_diff = (sum_comps - df[t]).abs()
            with np.errstate(divide="ignore", invalid="ignore"):
                rel_diff = abs_diff / df[t].replace(0, np.nan)
            for i in df.index:
                a = abs_diff.iloc[i]
                r = rel_diff.iloc[i] if pd.notnull(rel_diff.iloc[i]) else 0.0
                if (pd.notnull(a) and a > comp_abs_th) or (pd.notnull(r) and r > comp_rel_th):
                    rows.append({
                        "wallet_id": df.loc[i, wallet_col] if wallet_col in df.columns else "",
                        "pool_id": pid,
                        "reason": "component_sum_mismatch",
                        "metric": "abs(components_sum - breakdown_total)",
                        "value": float(a) if pd.notnull(a) else "",
                        "threshold": f"abs>{comp_abs_th} or rel>{comp_rel_th}"
                    })

    #reconstruction residual (best of simple candidates still off)
    if agg:
        pool_totals = [c for c in df.columns if c.endswith(".total_score") and ".score_breakdown." not in c]
        cand = df[pool_totals].sum(axis=1, skipna=True) if pool_totals else pd.Series(np.nan, index=df.index)

        if totals:
            cand2 = df[totals].sum(axis=1, skipna=True)
            err1 = (cand - df[agg]).abs()
            err2 = (cand2 - df[agg]).abs()
            cand = cand.where(err1 <= err2, cand2)

        abs_err = (cand - df[agg]).abs()
        with np.errstate(divide="ignore", invalid="ignore"):
            rel_err = abs_err / df[agg].replace(0, np.nan)

        for i in df.index:
            a = abs_err.iloc[i] if pd.notnull(abs_err.iloc[i]) else np.nan
            r = rel_err.iloc[i] if pd.notnull(rel_err.iloc[i]) else 0.0
            if (pd.notnull(a) and a > recon_abs_th) or (pd.notnull(r) and r > recon_rel_th):
                rows.append({
                    "wallet_id": df.loc[i, wallet_col] if wallet_col in df.columns else "",
                    "pool_id": "",
                    "reason": "reconstruction_error_high",
                    "metric": "abs(best_candidate - aggregated)",
                    "value": float(a) if pd.notnull(a) else "",
                    "threshold": f"abs>{recon_abs_th} or rel>{recon_rel_th}"
                })

    out = pd.DataFrame(rows, columns=["wallet_id","pool_id","reason","metric","value","threshold"])
    out.to_csv(path, index=False)
    return out
