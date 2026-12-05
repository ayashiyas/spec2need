import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["S2N_EMBEDDER"] = "tfidf"  # tests must run offline
import pytest  # noqa: E402
from s2n.extract import extract_rules  # noqa: E402
from s2n.pipeline import Spec2Need  # noqa: E402
from s2n.reviews import aspect_scores, suspicious  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return Spec2Need()


def test_budget_extraction():
    assert extract_rules("laptop under AED 3,000").budget_max == 3000
    assert extract_rules("I have 500 aed").budget_max == 500


def test_priorities():
    assert "durability" in extract_rules("my cable keeps breaking").priorities


def test_problem_maps_to_type(app):
    out = app.recommend("my phone cable keeps breaking where it bends")
    assert out["types"][0][0] in ("braided charging cable", "cable protector")
    assert out["results"]


def test_hard_budget_limit(app):
    out = app.recommend("my back hurts when I sit at my desk, under AED 100")
    assert all(r["price"] <= 100 for r in out["results"])


def test_photo_mode_override(app):
    out = app.recommend("", type_override="power bank")
    assert out["results"] and all(r["type"] == "power bank" for r in out["results"])


def test_suspicious_reviews():
    s = suspicious(["BEST PRODUCT EVER!!! BUY NOW!!!"] * 3 + ["Sturdy and works well."], [5, 5, 5, 4])
    assert s["flagged"] >= 3


def test_aspects_negation():
    a = aspect_scores(["It is not comfortable at all."])
    assert a["comfort"]["score"] < 0


def test_ui_escapes_html():
    from s2n import ui
    r = dict(name="<script>x</script>", type="t", rating=4.2, price=10.0, score=.5, why=["a"], bad=["b"], warn=[], aspects={}, url="")
    out = ui.product_card(1, r)
    assert "<script>" not in out and "&lt;script&gt;" in out
