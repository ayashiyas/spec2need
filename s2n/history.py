"""Price history: data/price_history.csv (product_id, date, price_aed). Missing file = no history."""
from pathlib import Path
import pandas as pd

COLS = ["product_id", "date", "price_aed"]


def load(data_dir):
    p = Path(data_dir) / "price_history.csv"
    if not p.exists():
        return pd.DataFrame(columns=COLS)
    df = pd.read_csv(p, parse_dates=["date"])
    return df.dropna().sort_values(["product_id", "date"])


def for_product(df, pid):
    return df[df.product_id == pid]
