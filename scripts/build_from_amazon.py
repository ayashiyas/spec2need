"""Builds data/products.csv + reviews.csv from the public Amazon Reviews 2023 dataset (McAuley Lab) by STREAMING the
first rows of a category file, so you do not download gigabytes.

  python scripts/build_from_amazon.py --category Cell_Phones_and_Accessories --items 300

NOT TESTED by the author (needs internet + Hugging Face access). The file paths follow the dataset page
(https://amazon-reviews-2023.github.io/ and https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023).
If a path 404s, open the dataset's Files tab and fix META/REVIEW below. Check the dataset licence before publishing.
Prices are in USD in the source; we convert with --usd-to-aed.
Afterwards you still must write data/taxonomy.json (see README step 5)."""
import argparse
import datetime
from collections import Counter
from pathlib import Path
import pandas as pd
from datasets import load_dataset

REPO = "hf://datasets/McAuley-Lab/Amazon-Reviews-2023/raw"
META = REPO + "/meta_categories/meta_{cat}.jsonl"
REVIEW = REPO + "/review_categories/{cat}.jsonl"
ROOT = Path(__file__).resolve().parent.parent


def stream(url, n):
    ds = load_dataset("json", data_files=url, split="train", streaming=True)
    for i, row in enumerate(ds):
        if i >= n:
            break
        yield row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--category", required=True)
    ap.add_argument("--items", type=int, default=300)
    ap.add_argument("--meta-rows", type=int, default=200000)
    ap.add_argument("--review-rows", type=int, default=300000)
    ap.add_argument("--min-reviews", type=int, default=8)
    ap.add_argument("--usd-to-aed", type=float, default=3.67)
    a = ap.parse_args()
    print("streaming reviews...")
    revs = [{"product_id": r["parent_asin"], "rating": r["rating"], "text": (r.get("text") or "").strip()}
            for r in stream(REVIEW.format(cat=a.category), a.review_rows) if r.get("text")]
    counts = Counter(r["product_id"] for r in revs)
    print("streaming metadata...")
    prods = []
    for m in stream(META.format(cat=a.category), a.meta_rows):
        pid = m.get("parent_asin")
        try:
            price = float(m.get("price"))
        except (TypeError, ValueError):
            continue
        if counts[pid] < a.min_reviews:
            continue
        imgs = (m.get("images") or {}).get("large") or []
        prods.append({"product_id": pid, "name": m["title"][:120], "product_type": "", "price_aed": round(price * a.usd_to_aed, 2),
                      "avg_rating": m.get("average_rating"), "rating_count": m.get("rating_number"),
                      "description": " ".join((m.get("features") or [])[:3])[:400] or m["title"],
                      "image_url": imgs[0] if imgs else "", "image_path": "", "url": f"https://www.amazon.com/dp/{pid}",
                      "updated": datetime.date.today().isoformat()})
        if len(prods) >= a.items:
            break
    keep = {p["product_id"] for p in prods}
    out = ROOT / "data"
    pd.DataFrame(prods).to_csv(out / "products.csv", index=False)
    pd.DataFrame([r for r in revs if r["product_id"] in keep]).to_csv(out / "reviews.csv", index=False)
    print(f"{len(prods)} products with >= {a.min_reviews} reviews saved. If this is tiny, raise --meta-rows and --review-rows.")
    print("NEXT: fill product_type for each product (README step 5), then write data/taxonomy.json.")


if __name__ == "__main__":
    main()
