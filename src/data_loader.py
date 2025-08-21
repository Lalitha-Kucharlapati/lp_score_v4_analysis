import pandas as pd
from .config import Cols

def load_csv(path: str, low_memory=True):
    df = pd.read_csv(path, low_memory=low_memory)

    if Cols.AGG_SCORE not in df.columns or Cols.WALLET_ID not in df.columns:
        raise ValueError("CSV missing wallet_id or aggregated_lp_score column")

    return df