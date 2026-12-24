"""Price Drop Intelligence: watchlist and alerts. Alerts show inside the app (and scripts/check_alerts.py)."""


def add(profile, pid, price, target=None):
    profile["watch"][pid] = {"price_then": float(price), "target": float(target) if target else None}


def remove(profile, pid):
    profile["watch"].pop(pid, None)


def alerts(profile, products):
    """-> list of watched products whose price went down or reached the target."""
    now = dict(zip(products.product_id, zip(products.name, products.price_aed)))
    out = []
    for pid, w in profile["watch"].items():
        if pid not in now:
            continue
        name, price = now[pid][0], float(now[pid][1])
        hit = bool(w.get("target")) and price <= w["target"]
        if price < w["price_then"] or hit:
            out.append({"product_id": pid, "name": name, "was": w["price_then"], "now": price, "target_hit": hit})
    return out
