"""AI Budget Optimiser: choose at most one product per category so the whole set is best within the budget.
Exact method (multiple-choice knapsack, dynamic programming), so the total can never exceed the budget."""
import json
import math
import re
from pathlib import Path
import numpy as np


def load_setups(data_dir):
    p = Path(data_dir) / "setups.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def detect(text, setups):
    t = text.lower()
    for name, s in setups.items():
        if any(re.search(rf"\b{re.escape(w)}\b", t) for w in [name] + s.get("words", [])):
            return name
    return None


def optimise(groups, budget):
    """groups: [(type, importance, [(value 0..1, price, item)])] -> {type: item}. Covering more categories matters most;
    among equal coverage it picks better products."""
    B = int(budget)
    best = np.zeros(B + 1)
    choices = []
    for _, imp, options in groups:
        new, pick = best.copy(), np.full(B + 1, -1)  # -1 = skip this category
        for j, (value, price, _item) in enumerate(options):
            c = math.ceil(price)
            if c > B:
                continue
            cand = best[:B + 1 - c] + imp * (1.0 + value)
            better = cand > new[c:] + 1e-9
            new[c:][better] = cand[better]
            pick[c:][better] = j
        best = new
        choices.append(pick)
    b, out = int(np.argmax(best)), {}  # argmax = cheapest among equally good sets
    for (typ, _imp, options), pick in zip(reversed(groups), reversed(choices)):
        j = pick[b]
        if j >= 0:
            out[typ] = options[j][2]
            b -= math.ceil(options[j][1])
    return out


def value_of(row, aspects):
    """0..1 quality from star rating and review evidence."""
    rev = (np.mean([d["score"] for d in aspects.values()]) + 1) / 2 if aspects else 0.5
    return float(0.5 * row["avg_rating"] / 5 + 0.5 * rev)


def build(app, setup, budget, profile=None):
    owned = set((profile or {}).get("owned_types", []))
    groups, skipped, unavailable = [], [], []
    for part in app.setups[setup]["parts"]:
        typ = part["type"]
        if typ in owned:
            skipped.append(typ)
            continue
        rows = app.cat.products[app.cat.products.product_type == typ].to_dict("records")
        opts = [(value_of(r, app.aspects.get(r["product_id"], {})), float(r["price_aed"]), app.card(r))
                for r in rows if app.fits(r, profile)[0]]
        if opts:
            groups.append((typ, float(part.get("importance", 1)), opts))
        else:
            unavailable.append(typ)
    chosen = optimise(groups, budget)
    items = [chosen[t] for t, _, _ in groups if t in chosen]
    total = sum(i["price"] for i in items)
    return {"items": items, "total": total, "left": budget - total, "owned": skipped,
            "missed": [t for t, _, _ in groups if t not in chosen], "unavailable": unavailable}
