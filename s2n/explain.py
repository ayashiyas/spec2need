"""Explanations built ONLY from retrieved facts. An LLM may reword them, never add to them."""
import os


def build(row, req, aspects, susp, type_score):
    why, bad, warn = [], [], []
    art = "an" if row.product_type[:1].lower() in "aeiou" else "a"
    why.append(f"Matches your need as {art} {row.product_type} ({type_score:.0%} match).")
    if req.budget_max:
        why.append(f"AED {row.price_aed:.0f} is within your AED {req.budget_max:.0f} limit.")
    else:
        why.append(f"Price: AED {row.price_aed:.0f}.")
    for a, d in sorted(aspects.items(), key=lambda kv: -kv[1]["score"]):
        if d["score"] >= 0.25 and d["n"] >= 2:
            why.append(f"Reviews are positive about {a} ({d['n']} mentions).")
    for a, d in sorted(aspects.items(), key=lambda kv: kv[1]["score"]):
        if d["score"] <= -0.1 and d["n"] >= 2:
            bad.append(f"Some reviewers criticise {a} ({d['n']} mentions).")
    if row.avg_rating < 4.0:
        bad.append(f"Average rating is {row.avg_rating:.1f} out of 5.")
    if susp["flagged"]:
        warn.append(f"{susp['flagged']} of {susp['total']} reviews look unusual ({'; '.join(susp['reasons'])}). "
                    "They are flagged for checking, not called fake.")
    if not bad:
        bad.append("No clear drawbacks found in the reviews we have.")
    return {"why": why[:4], "bad": bad[:3], "warn": warn}


def polish(facts: dict):
    """Optional: ask an LLM to reword the facts. Returns None if no key or on any error."""
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    try:
        import anthropic
        text = "\n".join(["Good: " + x for x in facts["why"]] + ["Not so good: " + x for x in facts["bad"]])
        msg = anthropic.Anthropic(api_key=key).messages.create(
            model=os.getenv("S2N_LLM_MODEL", "claude-haiku-5-5"), max_tokens=200,
            system="Reword these facts into 2 friendly sentences for a shopper. Use ONLY the facts given. Add nothing.",
            messages=[{"role": "user", "content": text}])
        return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text").strip()
    except Exception:
        return None
