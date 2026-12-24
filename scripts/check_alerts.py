"""Print price-drop alerts for the saved watchlist (needs memory turned on in the app)."""
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from s2n import memory, watch  # noqa: E402
from s2n.config import DATA  # noqa: E402

found = watch.alerts(memory.load(), pd.read_csv(DATA / "products.csv"))
for a in found:
    print(f"PRICE DROP: {a['name']}  AED {a['was']:.0f} -> AED {a['now']:.0f}")
if not found:
    print("No price drops.")
