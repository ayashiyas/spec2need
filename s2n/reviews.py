"""Aspect-level review sentiment (lexicon, no download) and suspicious-review flags."""
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

ASPECTS = {
    "durability": ["durable", "durability", "sturdy", "broke", "broken", "break", "last", "lasted", "lasts", "fray", "frayed", "flimsy", "solid", "built"],
    "comfort": ["comfort", "comfortable", "cushion", "soft", "support", "ache", "pain", "hurts"],
    "battery": ["battery", "charge", "charges", "charging", "power", "capacity"],
    "value": ["price", "value", "worth", "money", "expensive", "cost", "dirham"],
    "ease": ["easy", "setup", "set up", "assemble", "assembly", "simple", "hassle", "instructions"],
    "build": ["light", "heavy", "bulky", "compact", "size", "carry", "portable", "weight"],
}
POS = set("great good excellent sturdy solid comfortable easy light compact worth best amazing perfect love lasts lasted fast simple strong soft".split())
NEG = set("bad broke broken flimsy cheap hard heavy bulky expensive poor terrible hurts pain drains hassle confusing weak slow frayed fray".split())
NEGATORS = {"not", "no", "never", "hardly"}


def net_sentiment(sentence):
    toks = re.findall(r"[a-z']+", sentence.lower())
    s = 0
    for i, w in enumerate(toks):
        sign = 1 if w in POS else -1 if w in NEG else 0
        if sign and any(t in NEGATORS or t.endswith("n't") for t in toks[max(0, i - 3):i]):
            sign = -sign
        s += sign
    return s


def aspect_scores(texts):
    """-> {aspect: {'score': -1..1, 'n': mentions}}"""
    acc = {a: [] for a in ASPECTS}
    for t in texts:
        for sent in re.split(r"(?<=[.!?])\s+", t):
            low = sent.lower()
            for a, kws in ASPECTS.items():
                if any(re.search(rf"\b{re.escape(k)}", low) for k in kws):
                    acc[a].append(float(np.sign(net_sentiment(sent))))
    return {a: {"score": float(np.mean(v)), "n": len(v)} for a, v in acc.items() if v}


def suspicious(texts, ratings):
    """Flag odd reviews for CHECKING. Never claims a review is fake."""
    n = len(texts)
    flagged, reasons = set(), set()
    if n >= 2:
        try:
            sim = cosine_similarity(TfidfVectorizer().fit_transform(texts))
            np.fill_diagonal(sim, 0)
            for i in range(n):
                if sim[i].max() >= 0.85:
                    flagged.add(i)
                    reasons.add("near-duplicate of another review")
        except ValueError:
            pass
    for i, (t, r) in enumerate(zip(texts, ratings)):
        letters = [c for c in t if c.isalpha()]
        if len(letters) >= 8 and sum(c.isupper() for c in letters) / len(letters) > 0.7:
            flagged.add(i)
            reasons.add("mostly capital letters")
        if t.count("!") >= 3 and len(t) < 80:
            flagged.add(i)
            reasons.add("short and extremely excited")
        s = net_sentiment(t)
        if (r >= 4 and s <= -2) or (r <= 2 and s >= 2):
            flagged.add(i)
            reasons.add("stars do not match the text")
    return {"total": n, "flagged": len(flagged), "reasons": sorted(reasons)}
