"""The whole Spec2Need pipeline: understand -> map to types -> candidates -> hard limits -> rank -> explain."""
import json
from pathlib import Path
from . import alternatives, budget as budgeting, compat, explain, history, timing
from .catalogue import Catalogue
from .config import DATA
from .embed import get_embedder
from .extract import Requirements, extract
from .rank import rank
from .reviews import aspect_scores, suspicious
from .taxonomy import TypeMatcher, type_text

EMPTY_SUSP = {"total": 0, "flagged": 0, "reasons": []}


class Spec2Need:
    def __init__(self, data_dir=None):
        d = Path(data_dir) if data_dir else DATA
        self.cat = Catalogue(d)
        tax = json.load(open(d / "taxonomy.json", encoding="utf-8"))
        corpus = [type_text(t) for t in tax] + list(self.cat.products.description)
        self.emb = get_embedder(corpus)
        self.matcher = TypeMatcher(self.emb, d / "taxonomy.json")
        self.history = history.load(d)
        self.devices = compat.load_devices(d)
        self.setups = budgeting.load_setups(d)
        self.related = {t["type"]: t.get("related", []) for t in tax}
        self.aspects, self.susp = {}, {}
        for pid, g in self.cat.reviews.groupby("product_id"):
            self.aspects[pid] = aspect_scores(list(g.text))
            self.susp[pid] = suspicious(list(g.text), list(g.rating))

    @property
    def types(self):
        return self.matcher.names

    def fits(self, row, profile):
        return compat.check(row.get("connector"), (profile or {}).get("devices", []), self.devices)

    def timing(self, pid, price):
        return timing.advise(history.for_product(self.history, pid), float(price))

    def card(self, row):
        """Basic facts of one catalogue row (dict)."""
        return dict(product_id=row["product_id"], name=row["name"], type=row["product_type"],
                    price=float(row["price_aed"]), rating=float(row["avg_rating"]), url=row.get("url", ""),
                    image=row.get("image_path", ""), timing=self.timing(row["product_id"], row["price_aed"]))

    def recommend(self, text, weights=None, top_k=3, type_override=None, budget=None, profile=None):
        req = extract(text) if text.strip() else Requirements(text="")
        if budget:
            req.budget_max = float(budget)
        for p in (profile or {}).get("priorities", []):  # remembered preferences count like typed ones
            req.priorities.setdefault(p, 0.5)
        if type_override:
            matches = [(type_override, 1.0)]
        else:
            matches = self.matcher.match(text, k=3)
            top = matches[0][1]
            matches = [m for m in matches if m[1] >= 0.5 * top and m[1] > 0] or matches[:1]
        for attempt in range(2):  # 2nd attempt widens to all 3 closest types if the budget removed everything
            tscore = dict(matches)
            cands = self.cat.products[self.cat.products.product_type.isin(tscore)]
            removed, unfit = [], []
            if profile and profile.get("devices") and not cands.empty:
                ok = [self.fits(r, profile)[0] for r in cands.to_dict("records")]
                unfit = [n for n, o in zip(cands.name, ok) if not o]
                cands = cands[ok]
            if req.budget_max:
                removed = list(cands[cands.price_aed > req.budget_max].name)
                cands = cands[cands.price_aed <= req.budget_max]
            if not cands.empty or type_override or attempt:
                break
            matches = self.matcher.match(text, k=3)
        ranked = rank(cands, req, tscore, self.aspects, weights).head(top_k)
        results = []
        for r in ranked.itertuples():
            asp = self.aspects.get(r.product_id, {})
            facts = explain.build(r, req, asp, self.susp.get(r.product_id, EMPTY_SUSP), tscore[r.product_type])
            results.append(dict(product_id=r.product_id, name=r.name, type=r.product_type, price=float(r.price_aed),
                                rating=float(r.avg_rating), score=float(r.score), aspects=asp, url=r.url,
                                image=r.image_path, timing=self.timing(r.product_id, r.price_aed), **facts))
            note = self.fits(r._asdict(), profile)[1]
            if note:
                results[-1]["why"].insert(1, note)
        return dict(req=req, types=matches, results=results, removed=removed, unfit=unfit)
