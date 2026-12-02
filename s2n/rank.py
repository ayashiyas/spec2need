"""Rank candidates by match, price, rating and review evidence. Weights come from the What-If sliders."""
import numpy as np
import pandas as pd

PRIORITY_TO_ASPECT = {"durability": "durability", "comfort": "comfort", "portability": "build", "price": "value"}
DEFAULT_W = {"price": 0.25, "quality": 0.25, "reviews": 0.30, "match": 0.20}


def review_component(aspects, priorities):
    rel = [aspects[PRIORITY_TO_ASPECT[p]]["score"] for p in priorities
           if p in PRIORITY_TO_ASPECT and PRIORITY_TO_ASPECT[p] in aspects]
    if not rel:
        rel = [d["score"] for d in aspects.values()]
    return (float(np.mean(rel)) + 1) / 2 if rel else 0.5


def weights_for(req, weights=None):
    w = dict(weights or DEFAULT_W)
    if weights is None:  # the user's own words nudge the default weights
        w["price"] += 0.2 * req.priorities.get("price", 0)
        w["quality"] += 0.2 * req.priorities.get("quality", 0)
        w["reviews"] += 0.2 * max(req.priorities.get(k, 0) for k in ("durability", "comfort", "portability"))
    tot = sum(w.values()) or 1
    return {k: v / tot for k, v in w.items()}


def rank(cands: pd.DataFrame, req, type_scores: dict, aspects_by_id: dict, weights=None):
    if cands.empty:
        return cands
    w = weights_for(req, weights)
    lo, hi = cands.price_aed.min(), cands.price_aed.max()
    out = cands.copy()
    out["c_price"] = 1 - (out.price_aed - lo) / (hi - lo) if hi > lo else 1.0
    out["c_quality"] = out.avg_rating / 5
    out["c_reviews"] = [review_component(aspects_by_id.get(p, {}), req.priorities) for p in out.product_id]
    out["c_match"] = [min(type_scores.get(t, 0.0), 1.0) for t in out.product_type]
    out["score"] = (w["price"] * out.c_price + w["quality"] * out.c_quality +
                    w["reviews"] * out.c_reviews + w["match"] * out.c_match)
    return out.sort_values("score", ascending=False)
