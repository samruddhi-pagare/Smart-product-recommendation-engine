"""Protocol v2 (technical/evaluation-protocol-v2.md). Run: python -m src.backtest"""
from __future__ import annotations

import hashlib
import itertools
import json
from dataclasses import replace

import numpy as np
import pandas as pd

from src.data_processing import ROOT, load_transactions
from src.evaluation import (K, Evaluation, bootstrap_difference, cap_trade_off, choose_cap,
                            ranking_metrics, weight_grid)
from src.recommendation import Config, Recommender

PROTOCOL = ROOT / "technical" / "evaluation-protocol-v2.md"
RESULTS = ROOT / "reports" / "backtest_results.json"
HALF_LIVES = (None, 180, 60, 30)
NEIGHBOURS = (20, 50, 200)
POPULARITY_DAYS = (7, 14, 30, 60, 90, 180, 365)
HYBRID_DAYS = (14, 30, 90)


def window(df: pd.DataFrame, k: int, days: int = 90) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(everything before window k, window k); window 0 ends at the last date."""
    end = df["date"].max() - pd.Timedelta(days=days * k)
    start = end - pd.Timedelta(days=days)
    return df[df["date"] <= start], df[(df["date"] > start) & (df["date"] <= end)]


def popularity_vector(model: Recommender, past: pd.DataFrame, days: int) -> np.ndarray:
    recent = past[past["date"] > model.as_of - pd.Timedelta(days=days)]
    buyers = recent.groupby("item_id")["customer_id"].nunique()
    buyers = buyers.reindex(model.item_ids, fill_value=0).to_numpy(np.float32)
    return buyers / max(buyers.max(), 1)


def tune(past: pd.DataFrame, future: pd.DataFrame) -> dict[str, dict]:
    """Best settings per method on one tuning window."""
    best: dict[str, dict] = {}

    def offer(method: str, score: float, **settings) -> None:
        if method not in best or score > best[method]["ndcg"]:
            best[method] = {"ndcg": score, **settings}

    popular = None
    for half_life, neighbours in itertools.product(HALF_LIVES, NEIGHBOURS):
        model = Recommender(Config(neighbours, half_life, 30)).fit(past)
        ev = Evaluation(model, future)
        popular = popular or {d: popularity_vector(model, past, d) for d in POPULARITY_DAYS}
        for days, vector in popular.items():
            model.popularity = vector
            ev.parts["popularity"] = np.tile(vector, (len(ev.customers), 1))
            if (half_life, neighbours) == (HALF_LIVES[0], NEIGHBOURS[0]):
                offer("popularity", ev.ndcg("popularity"), popularity_days=days,
                      half_life_days=half_life, neighbours=neighbours)
            if days == 30:  # only a tie-breaker for these two
                for method in ("content", "collaborative"):
                    offer(method, ev.ndcg(method), popularity_days=days,
                          half_life_days=half_life, neighbours=neighbours)
            if days in HYBRID_DAYS:
                for weights in weight_grid():
                    model.config = replace(model.config, weights=weights)
                    offer("hybrid", ev.ndcg("hybrid"), popularity_days=days,
                          half_life_days=half_life, neighbours=neighbours, weights=weights)
        print(f"  half_life={half_life} neighbours={neighbours}", flush=True)
    return best



def fit_chosen(past: pd.DataFrame, settings: dict) -> Recommender:
    config = Config(settings["neighbours"], settings["half_life_days"], settings["popularity_days"],
                    tuple(settings.get("weights", Config().weights)))
    return Recommender(config).fit(past)


def cold_start(model: Recommender, future: pd.DataFrame) -> dict:
    """Popularity list scored for customers with no history before the window."""
    new = future[~future["customer_id"].isin(model.customer_index)]
    top = np.argsort(-model.popularity, kind="stable")[:K]
    rows = [ranking_metrics(list(top), {model.index[i] for i in items if i in model.index})
            for items in new.groupby("customer_id")["item_id"].agg(set)
            if any(i in model.index for i in items)]
    return {"customers": len(rows), **pd.DataFrame(rows).mean().to_dict()}


def run_fold(df: pd.DataFrame, k: int) -> dict:
    print(f"fold F{k}", flush=True)
    tune_past, tune_future = window(df, k + 1)
    past, future = window(df, k)
    settings = tune(tune_past, tune_future)

    test, per_user, models = {}, {}, {}
    for method, chosen in settings.items():
        models[method] = fit_chosen(past, chosen)
        test[method], per_user[method] = Evaluation(models[method], future).run(method)

    hybrid = models["hybrid"]
    best_single = max(("popularity", "content", "collaborative"), key=lambda m: settings[m]["ndcg"])

    def compare(other: str) -> dict:
        a, b = per_user["hybrid"]["ndcg"].align(per_user[other]["ndcg"], join="inner")
        return {"against": other, "relative_gain": float(a.mean() / b.mean() - 1),
                **bootstrap_difference(a, b)}

    tuning_model = fit_chosen(tune_past, settings["hybrid"])
    tuning_caps = cap_trade_off(Evaluation(tuning_model, tune_future))
    scored = Evaluation(hybrid, future)
    scored_caps = cap_trade_off(scored)
    cap = choose_cap(tuning_caps)

    everything = Evaluation(hybrid, future, new_items_only=False)
    own = everything.history.toarray() + 1e-4 * everything.parts["popularity"]
    repeat = {"hybrid": everything.run("hybrid")[0]["ndcg"],
              "buy_again": everything.measure(everything.top_k(own))[0]["ndcg"]}

    orders = past.groupby("customer_id")["invoice"].nunique().reindex(scored.customers)
    country = past.groupby("customer_id")["country"].last().reindex(scored.customers)
    groups = {"1 past order": orders == 1, "2-4 past orders": orders.between(2, 4),
              "5+ past orders": orders >= 5, "UK": country == "United Kingdom",
              "Non-UK": country != "United Kingdom"}
    segments = {}
    for name, mask in groups.items():
        ids = mask[mask].index
        segments[name] = {"customers": len(ids),
                          **{m: float(per_user[m]["ndcg"].reindex(ids).mean())
                             for m in ("popularity", "hybrid")}}

    return {
        "window": [str(future["date"].min().date()), str(future["date"].max().date())],
        "customers": len(scored.customers),
        "settings_from_tuning_window": settings,
        "scored": test,
        "hybrid_vs_popularity": compare("popularity"),
        "hybrid_vs_best_single": compare(best_single),
        "cap": {"chosen_on_tuning": cap,
                "tuning": tuning_caps, "scored": scored_caps,
                "ndcg_loss_on_scored": 1 - scored_caps[str(cap)]["ndcg"] / scored_caps[str(K)]["ndcg"]},
        "repeat_purchases_ndcg": repeat,
        "segments": segments,
        "cold_start_popularity": cold_start(models["popularity"], future),
    }


def verdicts(folds: dict) -> dict:
    confirm = [folds["F2"], folds["F3"]]
    return {
        "hybrid_beats_popularity": all(f["hybrid_vs_popularity"]["ci95_low"] > 0
                                       and f["hybrid_vs_popularity"]["relative_gain"] >= 0.10
                                       for f in confirm),
        "hybrid_beats_best_single": all(f["hybrid_vs_best_single"]["ci95_low"] > 0 for f in confirm),
        "adopt_category_cap": all(f["cap"]["chosen_on_tuning"] < K
                                  and f["cap"]["ndcg_loss_on_scored"] <= 0.01 for f in confirm),
        "buy_again_shelf_supported": all(f["repeat_purchases_ndcg"]["buy_again"]
                                         > f["repeat_purchases_ndcg"]["hybrid"] for f in confirm),
    }


def main() -> None:
    # Line endings are normalised so a Windows checkout gives the same hash.
    digest = hashlib.sha256(PROTOCOL.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    df = load_transactions()
    folds = {f"F{k}": run_fold(df, k) for k in (2, 3, 0)}
    RESULTS.write_text(json.dumps(
        {"protocol_sha256": digest, "verdicts": verdicts(folds), "folds": folds}, indent=2),
        encoding="utf-8")
    print(json.dumps(verdicts(folds), indent=2))


if __name__ == "__main__":
    main()
