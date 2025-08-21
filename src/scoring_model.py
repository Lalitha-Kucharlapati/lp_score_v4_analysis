import pandas as pd
import numpy as np

def reconstruct_scores(df: pd.DataFrame, agg_col="aggregated_lp_score") -> pd.DataFrame:
    out = pd.DataFrame(index=df.index)

    total_cols = [c for c in df.columns if c.endswith(".total_score") and ".score_breakdown." not in c]
    if total_cols:
        out["sum_pool_total"] = df[total_cols].sum(axis=1, skipna=True)

    bd_cols = [c for c in df.columns if c.endswith(".score_breakdown.total_score")]
    if bd_cols:
        out["sum_breakdown_total"] = df[bd_cols].sum(axis=1, skipna=True)

    tvl_cols = [c for c in df.columns if c.endswith(".tvl")]
    if total_cols and tvl_cols:
        try:
            num = (df[total_cols].values * df[tvl_cols].values).sum(axis=1)
            den = df[tvl_cols].sum(axis=1).replace({0: np.nan})
            out["tvl_weighted"] = num / den
        except Exception:
            pass

    #compare with real aggregated score
    out["real_score"] = df[agg_col]
    for col in [c for c in out.columns if c not in ["real_score"]]:
        out[f"abs_err_{col}"] = (out[col] - out["real_score"]).abs()

    return out

def component_coherence(df: pd.DataFrame) -> pd.DataFrame:
    comps = [c for c in df.columns if ".score_breakdown." in c and c.endswith("_score")]
    totals = [c for c in df.columns if c.endswith(".score_breakdown.total_score")]

    records = []
    for t in totals:
        pool_id = t.split(".")[1]  # e.g. lp_scores.0...
        sub_comps = [c for c in comps if f".{pool_id}." in c]
        if not sub_comps:
            continue
        sum_comps = df[sub_comps].sum(axis=1, skipna=True)
        diff = sum_comps - df[t]
        records.append(pd.DataFrame({"pool": pool_id, "diff": diff}))

    if records:
        return pd.concat(records, ignore_index=True)
    return pd.DataFrame()
