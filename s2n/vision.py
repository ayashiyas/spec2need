"""Photo mode: 'what is this object?' using CLIP (zero-shot over your product types + nearest catalogue photos)."""
import os
from pathlib import Path
import numpy as np


class VisionIdentifier:
    def __init__(self, types, products=None):
        from sentence_transformers import SentenceTransformer  # needs: pip install sentence-transformers
        self.m = SentenceTransformer(os.getenv("S2N_CLIP_MODEL", "clip-ViT-B-32"))
        self.types = list(types)
        self.T = self.m.encode([f"a photo of a {t}" for t in self.types], normalize_embeddings=True)
        self.products, self._P, self._ids = products, None, []

    def _open(self, img):
        from PIL import Image
        return img if hasattr(img, "convert") else Image.open(img).convert("RGB")

    def identify(self, img, k=3):
        """-> [(type, probability)] sorted high to low. Probabilities come from a softmax over CLIP similarity."""
        q = self.m.encode([self._open(img).convert("RGB")], normalize_embeddings=True)[0]
        s = 100 * (self.T @ q)
        p = np.exp(s - s.max())
        p /= p.sum()
        idx = np.argsort(-p)[:k]
        return [(self.types[i], float(p[i])) for i in idx]

    def _index(self):
        if self._P is None and self.products is not None:
            rows = [(r.product_id, r.image_path) for r in self.products.itertuples() if r.image_path and Path(r.image_path).exists()]
            self._ids = [r[0] for r in rows]
            self._P = self.m.encode([self._open(p).convert("RGB") for _, p in rows], normalize_embeddings=True) if rows else np.zeros((0, 1))
        return self._P

    def similar_products(self, img, k=3):
        """-> [(product_id, similarity)] using product photos in data/images (if you downloaded them)."""
        P = self._index()
        if P is None or len(P) == 0:
            return []
        q = self.m.encode([self._open(img).convert("RGB")], normalize_embeddings=True)[0]
        s = P @ q
        return [(self._ids[i], float(s[i])) for i in np.argsort(-s)[:k]]
