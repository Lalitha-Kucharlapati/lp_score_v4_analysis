import pandas as pd
from .config import Cols

def audit_category_breakdowns(df: pd.DataFrame) -> pd.DataFrame:
    cats = [c for c in df.columns if c.startswith(Cols.CATEGORY_PREFIX)]
    if not cats:
        return pd.DataFrame()

    out = pd.DataFrame(index=df.index)
    out["cat_sum"] = df[cats].sum(axis=1, skipna=True)
    out["final_score"] = df[Cols.AGG_SCORE]
    out["diff"] = out["cat_sum"] - out["final_score"]
    return out
