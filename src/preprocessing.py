import pandas as pd

def coerce_timestamps(df: pd.DataFrame) -> pd.DataFrame:
    # try to convert timestamp-like columns
    for c in df.columns:
        if "timestamp" in c:
            df[c] = pd.to_datetime(df[c], errors="coerce", utc=True)
    return df

def add_features(df: pd.DataFrame) -> pd.DataFrame:
    # sum of pool total scores
    pool_cols = [c for c in df.columns if c.endswith(".total_score") and ".score_breakdown." not in c]
    if pool_cols:
        df["sum_pool_total_score"] = df[pool_cols].sum(axis=1, skipna=True)

    # sum of breakdown totals
    bd_cols = [c for c in df.columns if c.endswith(".score_breakdown.total_score")]
    if bd_cols:
        df["sum_breakdown_total_score"] = df[bd_cols].sum(axis=1, skipna=True)

    # sum of categories
    cat_cols = [c for c in df.columns if c.startswith("lp_category_breakdown.")]
    if cat_cols:
        df["sum_category_breakdown"] = df[cat_cols].sum(axis=1, skipna=True)

    return df

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = coerce_timestamps(df)
    df = add_features(df)
    return df