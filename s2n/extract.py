"""Turn a plain-language need into structured requirements. LLM if a key exists, rules otherwise."""
import json
import os
import re
from dataclasses import dataclass, field

PRIORITY_WORDS = {
    "price": ["cheap", "cheapest", "affordable", "low cost", "inexpensive", "save money", "budget"],
    "quality": ["best", "high quality", "premium", "top quality"],
    "durability": ["durable", "strong", "sturdy", "lasts", "last", "break", "breaking", "breaks", "broken", "fray", "tough"],
    "portability": ["light", "lightweight", "portable", "carry", "carrying", "travel", "compact"],
    "comfort": ["comfortable", "comfort", "ache", "aches", "hurts", "pain", "sore", "soft"],
}
CUR = r"(?:aed|dhs?|dirhams?|\$|usd)?"
BUD = re.compile(rf"(?:under|below|less than|max(?:imum)?|within|up to|upto|budget(?: of| is)?|around|<)\s*{CUR}\s*(\d[\d,]*(?:\.\d+)?)", re.I)
BUD2 = re.compile(r"(\d[\d,]*(?:\.\d+)?)\s*(?:aed|dhs?|dirhams?)", re.I)


@dataclass
class Requirements:
    text: str
    budget_max: float | None = None
    priorities: dict = field(default_factory=dict)
    source: str = "rules"


def _num(s):
    return float(s.replace(",", ""))


def extract_rules(text):
    t = text.lower()
    m = BUD.search(t) or BUD2.search(t)
    pri = {}
    for k, words in PRIORITY_WORDS.items():
        if any(re.search(rf"\b{re.escape(w)}", t) for w in words):
            pri[k] = 1.0
    return Requirements(text=text, budget_max=_num(m.group(1)) if m else None, priorities=pri, source="rules")


SYSTEM = ("Extract shopping requirements from the user's message. Reply with JSON only, no other text: "
          '{"budget_max": number or null (in AED), "priorities": {"price":0-1,"quality":0-1,"durability":0-1,'
          '"portability":0-1,"comfort":0-1}}. Include only priorities the user implies.')


def extract_llm(text):
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    import anthropic
    client = anthropic.Anthropic(api_key=key)
    msg = client.messages.create(model=os.getenv("S2N_LLM_MODEL", "claude-haiku-5-5"), max_tokens=300,
                                 system=SYSTEM, messages=[{"role": "user", "content": text}])
    raw = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
    d = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
    pri = {k: float(v) for k, v in (d.get("priorities") or {}).items() if v}
    b = d.get("budget_max")
    return Requirements(text=text, budget_max=float(b) if b else None, priorities=pri, source="llm")


def extract(text):
    try:
        r = extract_llm(text)
        if r:
            return r
    except Exception as e:  # network, key, parse errors: fall back quietly
        print(f"[s2n] LLM extraction failed ({type(e).__name__}); using rules")
    return extract_rules(text)
