"""Measures product-type matching: keyword baseline vs your embedding matcher. Edit eval/needs_labelled.csv with YOUR
own need sentences (aim for 50+). Run:  python scripts/evaluate.py"""
import csv
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from s2n.pipeline import Spec2Need  # noqa: E402
from s2n.taxonomy import type_text  # noqa: E402

WORD = re.compile(r"[a-z]+")


def keyword_rank(need, tax):
    n = set(WORD.findall(need.lower()))
    scored = [(len(n & set(WORD.findall(type_text(t).lower()))), t["type"]) for t in tax]
    return [t for _, t in sorted(scored, key=lambda x: -x[0])]


def main():
    app = Spec2Need()
    rows = list(csv.DictReader(open(ROOT / "eval" / "needs_labelled.csv", encoding="utf-8")))
    res = {"keyword baseline": [0, 0], f"{app.emb.name} matcher": [0, 0]}
    for r in rows:
        kw = keyword_rank(r["need"], app.matcher.tax)
        em = [t for t, _ in app.matcher.match(r["need"], k=3)]
        for name, rank in (("keyword baseline", kw), (f"{app.emb.name} matcher", em)):
            res[name][0] += rank[0] == r["correct_type"]
            res[name][1] += r["correct_type"] in rank[:3]
    n = len(rows)
    print(f"{n} labelled needs")
    out = [["method", "top1", "top3"]]
    for k, (a, b) in res.items():
        out.append([k, f"{a / n:.2f}", f"{b / n:.2f}"])
        print(f"{k:22s} top-1 {a / n:.2f}   top-3 {b / n:.2f}")
    csv.writer(open(ROOT / "eval" / "results.csv", "w", newline="")).writerows(out)


if __name__ == "__main__":
    main()
