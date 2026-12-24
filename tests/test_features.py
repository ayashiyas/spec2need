import os
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["S2N_EMBEDDER"] = "tfidf"
import pandas as pd  # noqa: E402
import pytest  # noqa: E402
from s2n import alternatives, budget, memory, timing, watch  # noqa: E402
from s2n.pipeline import Spec2Need  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return Spec2Need()


def hist(prices):
    return pd.DataFrame({"date": pd.date_range("2026-01-01", periods=len(prices), freq="7D"), "price_aed": prices})


def test_timing_verdicts():
    assert timing.advise(hist([100] * 10), 120)["verdict"] == "wait"
    assert timing.advise(hist([100] * 10), 80)["verdict"] == "buy"
    assert timing.advise(hist([100, 90, 110] * 4), 100)["verdict"] == "fair"
    assert timing.advise(hist([100] * 3), 100)["verdict"] == "unknown"


def test_price_drop_alert():
    p = memory.new_profile()
    watch.add(p, "X", 3500)
    prods = pd.DataFrame([{"product_id": "X", "name": "Laptop", "price_aed": 3500}])
    assert not watch.alerts(p, prods)
    prods["price_aed"] = 3100
    assert watch.alerts(p, prods)[0]["now"] == 3100


def test_memory_needs_consent(tmp_path, monkeypatch):
    monkeypatch.setenv("S2N_PROFILE", str(tmp_path / "p.json"))
    monkeypatch.setenv("S2N_MEMORY", "file")
    p = memory.new_profile()
    p["devices"] = ["iPhone 15"]
    memory.save(p)
    assert not (tmp_path / "p.json").exists()
    p["consent"] = True
    memory.save(p)
    assert memory.load()["devices"] == ["iPhone 15"]
    memory.forget(p)
    assert not (tmp_path / "p.json").exists()


def test_device_compatibility(app):
    me = {"devices": ["iPhone 15"], "priorities": []}
    out = app.recommend("I need a charger for my phone", profile=me, top_k=6, type_override="wall charger")
    assert out["results"] and "BasicCharge 5W Lightning Kit" in out["unfit"]


def test_alternatives_respect_budget(app):
    out = alternatives.find(app, type_name="hair styler", budget=500)
    assert out["items"] and all(i["price"] <= 500 for i in out["items"])
    assert all(i["loses"] for i in out["items"])


def test_budget_never_exceeded(app):
    for name in app.setups:
        for total in (50, 300, 1000, 2000, 4000, 9000):
            assert budget.build(app, name, total)["total"] <= total


def test_budget_skips_owned(app):
    out = budget.build(app, "gaming setup", 4000, {"owned_types": ["gaming monitor"], "devices": []})
    assert "gaming monitor" in out["owned"]
    assert all(i["type"] != "gaming monitor" for i in out["items"])


def test_optimiser_is_best():
    groups = [("a", 1, [(0.2, 10, "a1"), (0.9, 60, "a2")]), ("b", 1, [(0.5, 50, "b1"), (0.8, 90, "b2")])]
    assert budget.optimise(groups, 100) == {"a": "a1", "b": "b2"}


def test_setup_detection(app):
    assert budget.detect("I want to build a gaming setup", app.setups) == "gaming setup"
