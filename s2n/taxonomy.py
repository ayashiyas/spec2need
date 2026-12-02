"""Maps a free-text problem to product TYPES (the 'what is this thing called?' step)."""
import json
import numpy as np
from .config import DATA


def type_text(t):
    return " ".join([t["type"]] + t.get("aliases", []) + t.get("problems", []))


class TypeMatcher:
    def __init__(self, embedder, path=None):
        self.tax = json.load(open(path or DATA / "taxonomy.json", encoding="utf-8"))
        self.names = [t["type"] for t in self.tax]
        self.texts = [type_text(t) for t in self.tax]
        self.emb = embedder
        self.X = embedder.encode(self.texts)

    def match(self, text, k=3):
        s = self.X @ self.emb.encode([text])[0]
        idx = np.argsort(-s)[:k]
        return [(self.names[i], float(max(s[i], 0.0))) for i in idx]
