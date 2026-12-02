"""Downloads product photos listed in data/products.csv (column image_url) into data/images and fills image_path.
Used by photo mode's 'closest catalogue photos'. Respect each site's terms of use. Run: python scripts/download_images.py"""
import sys
from pathlib import Path
import pandas as pd
import requests
ROOT = Path(__file__).resolve().parent.parent
csv_path = ROOT / "data" / "products.csv"
df = pd.read_csv(csv_path)
if "image_url" not in df:
    sys.exit("products.csv has no image_url column. Add one first (build_from_amazon.py does this).")
out = ROOT / "data" / "images"
out.mkdir(exist_ok=True)
paths = []
for r in df.itertuples():
    p = out / f"{r.product_id}.jpg"
    if isinstance(r.image_url, str) and r.image_url.startswith("http") and not p.exists():
        try:
            resp = requests.get(r.image_url, timeout=15)
            resp.raise_for_status()
            p.write_bytes(resp.content)
        except Exception as e:
            print("skip", r.product_id, type(e).__name__)
    paths.append(str(p) if p.exists() else "")
df["image_path"] = paths
df.to_csv(csv_path, index=False)
print(sum(bool(x) for x in paths), "images saved")
