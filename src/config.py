from dataclasses import dataclass

@dataclass(frozen=True)
class Paths:
    OUTPUTS_DIR: str = "outputs"
    FIGURES_DIR: str = "outputs/figures"
    ANOMALIES_CSV: str = "outputs/anomalies.csv"

class Cols:
    AGG_SCORE = "aggregated_lp_score"
    WALLET_ID = "wallet_id"
    CATEGORY_PREFIX = "lp_category_breakdown."
    POOL_PREFIX = "lp_scores."