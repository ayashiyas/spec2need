"""Best Time to Buy. Compares today's price with RECORDED past prices. It never predicts the future."""
MIN_POINTS = 8      # fewer records than this: say nothing
MIN_DAYS = 30       # records must cover at least this long
BAND = 0.05         # 5% above or below average counts as different
NOTE = "Based on past recorded prices only. It does not promise any future price."


def advise(hist, current):
    """hist: one product's rows (date, price_aed). -> dict with verdict, text, stats."""
    days = (hist.date.max() - hist.date.min()).days if len(hist) else 0
    if len(hist) < MIN_POINTS or days < MIN_DAYS:
        return {"verdict": "unknown", "label": "Not enough history",
                "text": f"Only {len(hist)} price records so far. No advice yet."}
    avg, low, high = float(hist.price_aed.mean()), float(hist.price_aed.min()), float(hist.price_aed.max())
    diff = (current - avg) / avg
    if diff >= BAND:
        verdict, label = "wait", "Waiting may be worthwhile"
        text = f"AED {current:.0f} is {diff:.0%} above the recorded average of AED {avg:.0f}."
    elif diff <= -BAND or current <= low * 1.02:
        verdict, label = "buy", "Good time to buy"
        text = f"AED {current:.0f} compares well: average AED {avg:.0f}, lowest AED {low:.0f}."
    else:
        verdict, label = "fair", "Usual price"
        text = f"AED {current:.0f} is close to the recorded average of AED {avg:.0f}."
    return {"verdict": verdict, "label": label, "text": f"{text} ({days} days of records.)",
            "avg": avg, "low": low, "high": high, "days": days}
