"""Record real prices by hand.
  python scripts/update_price.py P007 550      set today's price of one product
  python scripts/update_price.py --snapshot    save today's price of every product (run after checking the shops)
"""
import argparse
import datetime
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from s2n.config import DATA  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("product_id", nargs="?")
    ap.add_argument("price", nargs="?", type=float)
    ap.add_argument("--snapshot", action="store_true")
    a = ap.parse_args()
    prods = pd.read_csv(DATA / "products.csv")
    today = datetime.date.today().isoformat()
    if a.snapshot:
        rows = prods[["product_id", "price_aed"]].copy()
    else:
        if not a.product_id or not a.price or a.price <= 0:
            ap.error("give a product_id and a price above 0, or --snapshot")
        hit = prods.product_id == a.product_id
        if not hit.any():
            sys.exit(f"No product {a.product_id}")
        prods["price_aed"] = prods.price_aed.astype(float)
        prods.loc[hit, "price_aed"] = a.price
        prods.loc[hit, "updated"] = today
        prods.to_csv(DATA / "products.csv", index=False)
        rows = prods.loc[hit, ["product_id", "price_aed"]].copy()
    rows.insert(1, "date", today)
    p = DATA / "price_history.csv"
    old = pd.read_csv(p) if p.exists() else pd.DataFrame(columns=rows.columns)
    pd.concat([old, rows]).drop_duplicates(["product_id", "date"], keep="last").to_csv(p, index=False)
    print(f"saved {len(rows)} price record(s) for {today}")


if __name__ == "__main__":
    main()
