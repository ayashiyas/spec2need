"""Text embeddings. Tries sentence-transformers, falls back to TF-IDF so the project always runs."""
import os
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


def _norm(x):
    n = np.linalg.norm(x, axis=1, keepdims=True)
    n[n == 0] = 1
    return x / n


class TfidfEmbedder:
    name = "tfidf"

    def __init__(self, corpus):
        self.v = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words="english",
                                 max_features=4000).fit(list(corpus))

    def encode(self, texts):
        return _norm(self.v.transform(list(texts)).toarray())


class SBertEmbedder:
    name = "sbert"

    def __init__(self, model):
        from sentence_transformers import SentenceTransformer
        self.m = SentenceTransformer(model)

    def encode(self, texts):
        return np.asarray(self.m.encode(list(texts), normalize_embeddings=True, show_progress_bar=False))


def get_embedder(corpus):
    mode = os.getenv("S2N_EMBEDDER", "auto").lower()
    if mode in ("auto", "sbert"):
        try:
            return SBertEmbedder(os.getenv("S2N_SBERT_MODEL", "sentence-transformers/all-MiniLM-L6-v2"))
        except Exception as e:
            if mode == "sbert":
                raise
            print(f"[s2n] sentence-transformers not usable ({type(e).__name__}); using TF-IDF")
    return TfidfEmbedder(corpus)
