"""AI Alternative Finder: cheaper products doing the same job, and what you give up."""


def features(value):
    return {f.strip() for f in str(value or "").split(";") if f.strip()}


def compare(ref, alt, ref_aspects, alt_aspects):
    """-> (keeps, loses). Built only from catalogue features, ratings and review scores."""
    rf, af = features(ref.get("features")), features(alt.get("features"))
    keeps = sorted(rf & af)
    loses = [f"No {f}" for f in sorted(rf - af)]
    if alt["avg_rating"] < ref["avg_rating"] - 0.2:
        loses.append(f"Lower rating ({alt['avg_rating']:.1f} vs {ref['avg_rating']:.1f})")
    for a, d in ref_aspects.items():
        o = alt_aspects.get(a)
        if o and o["score"] < d["score"] - 0.3:
            loses.append(f"Reviewers rate {a} lower")
    return keeps, loses or ["No clear sacrifice in the data we have"]


def find(app, ref_id=None, type_name=None, budget=None, profile=None, limit=3):
    """Give ref_id (a catalogue product) OR type_name (user wants something we do not stock, e.g. a brand name).
    For a type, the reference is the most expensive catalogue product of that type."""
    prods = app.cat.products
    if ref_id:
        ref = prods[prods.product_id == ref_id].iloc[0].to_dict()
        cap = ref["price_aed"] - 0.01
    else:
        same = prods[prods.product_type == type_name]
        if same.empty:
            return {"ref": None, "items": [], "other_fixes": []}
        ref = same.sort_values("price_aed").iloc[-1].to_dict()
        cap = float("inf")
    if budget:
        cap = min(cap, float(budget))

    def build(types):
        c = prods[prods.product_type.isin(types) & (prods.price_aed <= cap) & (prods.product_id != ref["product_id"])]
        items = []
        for row in c.to_dict("records"):
            if not app.fits(row, profile)[0]:
                continue
            keeps, loses = compare(ref, row, app.aspects.get(ref["product_id"], {}), app.aspects.get(row["product_id"], {}))
            items.append({**app.card(row), "keeps": keeps, "loses": loses,
                          "saves": float(ref["price_aed"] - row["price_aed"])})
        # fewest losses first, then better rating, then cheaper
        items.sort(key=lambda i: (len(i["loses"]), -i["rating"], i["price"]))
        return items[:limit]

    related = app.related.get(ref["product_type"], [])
    return {"ref": {**app.card(ref), "features": sorted(features(ref.get("features")))},
            "items": build([ref["product_type"]]), "other_fixes": build(related) if related else []}
