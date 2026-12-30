"""Unit tests on a small hand-made dataset (no download needed)."""
import os
import sqlite3
import subprocess
import sys
from contextlib import closing

import numpy as np
import pandas as pd
import pytest

from src import analytics, experiment
from src.backtest import window
from src.data_processing import ROOT, categorise, clean
from src.evaluation import Evaluation, choose_cap, ranking_metrics, temporal_split
from src.recommendation import Config, Recommender

NAMES = {"10001": "RED LUNCH BAG", "10002": "BLUE LUNCH BAG", "10003": "CHRISTMAS STAR",
         "10004": "GARDEN TROWEL", "10005": "WHITE CANDLE"}


def rows(purchases):
    return pd.DataFrame([
        {"invoice": f"{c}-{d}", "item_id": i, "description": NAMES[i], "quantity": 1,
         "date": pd.Timestamp(d), "price": 2.0, "customer_id": c, "country": "United Kingdom"}
        for c, i, d in purchases])


@pytest.fixture
def model():
    data = rows([(1, "10001", "2011-01-01"), (1, "10004", "2011-01-02"),
                 (2, "10001", "2011-01-03"), (2, "10004", "2011-01-04"),
                 (3, "10003", "2011-01-05"), (4, "10003", "2011-01-06"),
                 (5, "10003", "2011-01-07"), (6, "10002", "2011-01-08"),
                 (7, "10001", "2011-01-09"), (8, "10005", "2011-01-09")])
    return Recommender(Config(neighbours=3, half_life_days=None, popularity_days=30)).fit(data)


def test_clean_removes_cancellations_fees_and_anonymous_rows():
    raw = pd.DataFrame({
        "Invoice": ["1", "C2", "3", "4", "1"], "StockCode": ["10001", "10001", "POST", "10001", "10001"],
        "Description": ["BAG"] * 5, "Quantity": [1, -1, 1, 1, 1],
        "InvoiceDate": ["2011-01-01"] * 5, "Price": [1.0] * 5,
        "Customer ID": [1, 1, 1, None, 1], "Country": ["UK"] * 5})
    out, log = clean(raw)
    assert len(out) == 1
    assert log["removed_exact_duplicates"] == log["removed_cancellations"] == 1
    assert log["removed_non_product_codes"] == log["removed_missing_customer_id"] == 1


def test_categories():
    assert categorise("RED LUNCH BAG") == "Bags & Accessories"
    assert categorise("SOMETHING ELSE") == "Other Gifts"


def test_cold_start_uses_popularity(model):
    out = model.recommend(model.history_vector([]), 2)
    assert out[0]["item_id"] in {"10001", "10003"}
    assert out[0]["reason"].startswith("Popular")


def test_recommendations_exclude_seen_and_respect_filters(model):
    history = model.history_vector(["10001"])
    ids = [c["item_id"] for c in model.recommend(history, 5)]
    assert "10001" not in ids and len(ids) == len(set(ids))
    only = model.recommend(history, 5, categories=["Christmas & Seasonal"])
    assert [c["item_id"] for c in only] == ["10003"]
    assert model.recommend(history, 5, max_price=1.0) == []


def test_collaborative_and_content_find_different_neighbours(model):
    history = model.history_vector(["10001"])
    assert model.recommend(history, 1, method="collaborative")[0]["item_id"] == "10004"
    assert model.recommend(history, 1, method="content")[0]["item_id"] == "10002"
    assert "Red Lunch Bag" in model.recommend(history, 1, method="collaborative")[0]["reason"]


def test_similar_never_returns_the_item_itself(model):
    assert "10001" not in [c["item_id"] for c in model.similar("10001", 4)]


def test_ranking_metrics_known_values():
    m = ranking_metrics([5, 1, 7], {1, 9}, k=3)
    assert m["precision"] == pytest.approx(1 / 3)
    assert m["recall"] == 0.5
    assert m["ndcg"] == pytest.approx((1 / np.log2(3)) / (1 + 1 / np.log2(3)))
    assert m["map"] == 0.25
    assert m["hit_rate"] == 1


def test_temporal_split_has_no_overlap():
    data = rows([(1, "10001", "2011-01-01"), (1, "10002", "2011-05-01"), (1, "10003", "2011-09-01")])
    train, val, test = temporal_split(data)
    assert train["date"].max() < val["date"].min() <= val["date"].max() < test["date"].min()
    assert len(train) + len(val) + len(test) == len(data)


def test_evaluation_ignores_already_owned_items(model):
    future = rows([(1, "10001", "2011-02-01"), (1, "10002", "2011-02-01")])
    ev = Evaluation(model, future)
    assert ev.relevant == [{model.index["10002"]}]


def test_event_funnel(tmp_path):
    db = tmp_path / "events.db"
    analytics.log_events("s", "B", "for_you", ["1", "2"], "impression", db)
    analytics.log_events("s", "B", "for_you", ["1"], "click", db)
    assert analytics.funnel(db).loc[0, "ctr"] == 0.5


def test_experiment_maths_and_decisions():
    assert 8000 < experiment.sample_size_per_group(0.10, 0.10) < 16000
    assert experiment.assign("42") == experiment.assign("42")
    win = experiment.two_proportion_test(500, 10000, 650, 10000)
    assert experiment.decide(win, True, 0.05, 1.0)[0] == "Ship"
    assert experiment.decide(win, False, 0.05, 1.0)[0] == "Stop"
    assert experiment.decide(win, True, 0.05, 0.0)[0] == "Invalid"
    flat = experiment.two_proportion_test(500, 10000, 505, 10000)
    assert experiment.decide(flat, True, 0.05, 1.0)[0] == "Iterate"


def test_category_cap_and_buy_again(model):
    history = model.history_vector(["10004"])
    capped = model.recommend(history, 4, max_per_category=1)
    assert len(capped) == 4 and len({c["category"] for c in capped[:3]}) == 3
    assert [c["item_id"] for c in model.buy_again(history)] == ["10004"]


def test_choose_cap_respects_accuracy_floor():
    table = {"2": {"ndcg": 0.08, "diversity": 0.95}, "3": {"ndcg": 0.0995, "diversity": 0.93},
             "10": {"ndcg": 0.10, "diversity": 0.88}}
    assert choose_cap(table) == 3


def test_fast_ndcg_matches_reference(model, monkeypatch):
    import src.evaluation as evaluation
    monkeypatch.setattr(evaluation, "K", 3)
    ev = Evaluation(model, rows([(1, "10002", "2011-02-01"), (2, "10005", "2011-02-01")]))
    top = ev.top_k(model.scores(ev.history, "hybrid", ev.parts), 3)
    reference = np.mean([ranking_metrics(list(r), rel, 3)["ndcg"] for r, rel in zip(top, ev.relevant)])
    monkeypatch.setattr(ev, "top_k", lambda scores: top)
    assert ev.ndcg("hybrid") == pytest.approx(reference)


def test_backtest_windows_are_ordered():
    data = rows([(1, "10001", "2010-01-01"), (1, "10002", "2010-08-01"), (1, "10003", "2011-01-01")])
    past, future = window(data, 1)
    assert past["date"].max() < future["date"].min()
    assert future["date"].max() <= data["date"].max() - pd.Timedelta(days=90)


def test_assignment_is_persistent_balanced_and_scoped():
    first = experiment.context(123, "abc")
    assert first == experiment.context(123, "different-visitor-id")
    assert first["source"] == "experiment" and first["eligible"]
    share_b = np.mean([experiment.context(i, "x")["variant"] == "B" for i in range(4000)])
    assert 0.47 < share_b < 0.53
    assert not experiment.context(None, "abc")["eligible"]
    assert not experiment.context(123, "abc", preview="B")["eligible"]
    assert experiment.context(123, "abc", opted_out=True)["source"] == "opted_out"


def test_experiment_summary_ignores_previews_and_other_shelves(tmp_path):
    db = tmp_path / "events.db"
    real = {"unit": "c-1", "source": "experiment", "eligible": True}
    analytics.log_events("s", "B", "main", ["1"], "impression", db, **real)
    analytics.log_events("s", "B", "trending", ["1"], "click", db, **real)
    analytics.log_events("s", "B", "main", ["1"], "click", db, unit="c-2", source="preview")
    table = analytics.experiment_summary(db).set_index("variant")
    assert table.loc["B", "exposed_users"] == 1 and table.loc["B", "clicked_users"] == 0


def test_old_event_database_is_migrated(tmp_path):
    db = tmp_path / "events.db"
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("CREATE TABLE events (ts TEXT, session TEXT, variant TEXT, surface TEXT, "
                    "item_id TEXT, event TEXT)")
    analytics.log_events("s", "A", "main", ["1"], "impression", db)
    assert analytics.funnel(db).loc[0, "impression"] == 1


def test_session_signals_explain_their_origin(model):
    history = model.session_history(model.history_vector([]), [], ["10001", "10001"])
    assert history.data.tolist() == [2.0]  # basket weight, duplicates counted once
    card = model.recommend(history, 1, method="content", basket=["10001"])[0]
    assert card["reason"].endswith("in your basket")
    viewed = model.recommend(history, 1, method="content", viewed=["10001"])[0]
    assert viewed["reason"].endswith("which you viewed")


def test_dismissed_products_are_removed_and_similar_ones_pushed_down(model):
    history = model.history_vector(["10004"])
    hidden = [c["item_id"] for c in model.recommend(history, 4, exclude=["10001"])]
    assert "10001" not in hidden and len(hidden) == 3
    penalised = [c["item_id"] for c in model.recommend(history, 4, dismissed=["10001"])]
    assert "10001" not in penalised
    assert penalised.index("10002") >= hidden.index("10002")  # the other lunch bag
    assert [c["item_id"] for c in model.buy_again(history, exclude=["10004"])] == []


def test_experimental_ranking_is_never_analysed():
    who = experiment.context(123, "abc", experimental=True)
    assert who["source"] == "experimental" and not who["eligible"]


def test_summary_reports_guardrail_rates(tmp_path):
    db = tmp_path / "events.db"
    real = {"unit": "c-1", "source": "experiment", "eligible": True}
    for event in ("impression", "add_to_basket", "hide"):
        analytics.log_events("s", "B", "main", ["1"], event, db, **real)
    row = analytics.experiment_summary(db).set_index("variant").loc["B"]
    assert row["add_rate"] == 1 and row["hide_rate"] == 1 and row["click_rate"] == 0


def test_participant_is_always_personalised_unless_asked(tmp_path):
    who = experiment.study_context("P01")
    assert (who["unit"], who["variant"], who["source"], who["eligible"]) == ("p-P01", "B", "study", False)
    assert experiment.study_context("P01", popular=True)["variant"] == "A"
    assert experiment.study_context("P01", opted_out=True)["variant"] == "A"
    assert not experiment.PARTICIPANT_CODE.fullmatch("") and not experiment.PARTICIPANT_CODE.fullmatch("P 1")


def test_participant_events_are_attributed_and_never_analysed(tmp_path):
    db = tmp_path / "events.db"
    for code in ("P01", "P02"):
        analytics.log_events("s" + code, "B", "main", ["1"], "impression", db,
                             **{k: v for k, v in experiment.study_context(code).items() if k != "variant"})
    assert analytics.unit_events("p-P01", db) == {"impression": 1}
    assert analytics.experiment_summary(db)["exposed_users"].sum() == 0


def test_pilot_events_file_is_separate_from_the_default():
    code = "from src import analytics; print(analytics.EVENTS_DB.name)"
    run = lambda env: subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True,
                                     text=True, check=True).stdout.strip()
    env = {k: v for k, v in os.environ.items() if k != "BRIGHTNEST_EVENTS_DB"}
    assert run(env) == "events.db"
    assert run({**env, "BRIGHTNEST_EVENTS_DB": "data/pilot_events.db"}) == "pilot_events.db"
