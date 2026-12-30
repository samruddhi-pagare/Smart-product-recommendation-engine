"""Offline, time-based evaluation. Run: python -m src.evaluation

train   : everything before the validation window
validate: next 90 days, used to choose every setting
test    : final 90 days, used once to report results
"""
from __future__ import annotations

import itertools
import json
import time
from dataclasses import asdict, replace

import numpy as np
import pandas as pd

from src.data_processing import ROOT, load_transactions
from src.recommendation import METHODS, Config, Recommender

RESULTS = ROOT / "reports" / "evaluation_results.json"
K = 10


def temporal_split(df: pd.DataFrame, window_days: int = 90):
    test_start = df["date"].max() - pd.Timedelta(days=window_days)
    val_start = test_start - pd.Timedelta(days=window_days)
    train = df[df["date"] <= val_start]
    val = df[(df["date"] > val_start) & (df["date"] <= test_start)]
    test = df[df["date"] > test_start]
    return train, val, test


def ranking_metrics(ranked: list[int], relevant: set[int], k: int = K) -> dict[str, float]:
    """Precision, recall, NDCG, average precision and hit rate for one list."""
    hits = np.array([item in relevant for item in ranked[:k]], dtype=float)
    if not relevant:
        raise ValueError("relevant must not be empty")
    discounts = 1 / np.log2(np.arange(2, k + 2))
    ideal = discounts[: min(len(relevant), k)].sum()
    precision_at = np.cumsum(hits) / np.arange(1, len(hits) + 1)
    return {
        "precision": hits.sum() / k,
        "recall": hits.sum() / len(relevant),
        "ndcg": float((hits * discounts[: len(hits)]).sum() / ideal),
        "map": float((precision_at * hits).sum() / min(len(relevant), k)),
        "hit_rate": float(hits.any()),
    }


class Evaluation:
    """Pre-computes what is shared between methods for one past/future pair."""

    def __init__(self, model: Recommender, future: pd.DataFrame, new_items_only: bool = True):
        self.model = model
        known = future[future["customer_id"].isin(model.customer_index)
                       & future["item_id"].isin(model.index)]
        bought = known.groupby("customer_id")["item_id"].agg(set)
        self.customers, self.relevant = [], []
        for customer, items in bought.items():
            relevant = {model.index[i] for i in items}
            if new_items_only:
                relevant -= set(model.customer_history(customer).indices)
            if relevant:
                self.customers.append(customer)
                self.relevant.append(relevant)
        rows = [model.customer_index[c] for c in self.customers]
        self.history = model.history[rows]
        self.parts = model.components(self.history)
        self.new_items_only = new_items_only

    def top_k(self, scores: np.ndarray, k: int = K) -> np.ndarray:
        if self.new_items_only:
            scores = scores.copy()
            scores[self.history.nonzero()] = -np.inf
        idx = np.argpartition(-scores, k, axis=1)[:, :k]
        order = np.argsort(-np.take_along_axis(scores, idx, axis=1), axis=1, kind="stable")
        return np.take_along_axis(idx, order, axis=1)

    def measure(self, top: np.ndarray) -> tuple[dict[str, float], pd.DataFrame]:
        per_user = pd.DataFrame(
            [ranking_metrics(list(row), rel) for row, rel in zip(top, self.relevant)],
            index=self.customers)
        summary = per_user.mean().to_dict()
        m = self.model
        summary["coverage"] = len(np.unique(top)) / len(m.item_ids)
        diversity = []
        for row in top:
            sim = (m.text[row] @ m.text[row].T).toarray()
            diversity.append(1 - (sim.sum() - np.trace(sim)) / (len(row) * (len(row) - 1)))
        summary["diversity"] = float(np.mean(diversity))
        summary["novelty"] = float(np.mean(-np.log2(np.maximum(m.item_reach[top], 1e-12))))
        return summary, per_user

    def ndcg(self, method: str) -> float:
        # Same value as the mean of ranking_metrics()["ndcg"], computed in one pass.
        top = self.top_k(self.model.scores(self.history, method, self.parts))
        if not hasattr(self, "_truth"):
            self._truth = np.zeros((len(self.relevant), len(self.model.item_ids)), bool)
            for row, items in enumerate(self.relevant):
                self._truth[row, list(items)] = True
        discounts = 1 / np.log2(np.arange(2, K + 2))
        ideal = np.cumsum(discounts)[np.minimum(self._truth.sum(axis=1), K) - 1]
        hits = np.take_along_axis(self._truth, top, axis=1)
        return float(((hits * discounts).sum(axis=1) / ideal).mean())

    def run(self, method: str) -> tuple[dict[str, float], pd.DataFrame]:
        return self.measure(self.top_k(self.model.scores(self.history, method, self.parts)))


def diversify(model: Recommender, scores: np.ndarray, top: np.ndarray, max_per_category: int) -> np.ndarray:
    """Re-rank each user's candidates so one category cannot fill the list."""
    category = model.items["category"].to_numpy()
    out = np.empty((len(top), K), dtype=int)
    for u, candidates in enumerate(top):
        chosen, spare, seen = [], [], {}
        for item in candidates:
            if seen.get(category[item], 0) < max_per_category:
                chosen.append(item)
                seen[category[item]] = seen.get(category[item], 0) + 1
            else:
                spare.append(item)
        out[u] = (chosen + spare)[:K]
    return out


def cap_trade_off(ev: Evaluation, caps=(2, 3, 4, K)) -> dict:
    """Hybrid metrics under each limit of products per category."""
    scores = ev.model.scores(ev.history, "hybrid", ev.parts)
    candidates = ev.top_k(scores, 50)
    return {str(cap): ev.measure(diversify(ev.model, scores, candidates, cap))[0] for cap in caps}


def choose_cap(trade_off: dict, max_ndcg_loss: float = 0.01) -> int:
    """Most diverse cap that keeps NDCG within `max_ndcg_loss` of no cap."""
    floor = trade_off[str(K)]["ndcg"] * (1 - max_ndcg_loss)
    allowed = [cap for cap, m in trade_off.items() if m["ndcg"] >= floor]
    return int(max(allowed, key=lambda cap: trade_off[cap]["diversity"]))


def bootstrap_difference(a: pd.Series, b: pd.Series, draws: int = 2000, seed: int = 7) -> dict:
    """95% interval for mean(a - b) over the same customers."""
    diff = (a - b).to_numpy()
    rng = np.random.default_rng(seed)
    means = [diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(draws)]
    low, high = np.percentile(means, [2.5, 97.5])
    return {"mean": float(diff.mean()), "ci95_low": float(low), "ci95_high": float(high)}


def weight_grid(step: int = 5):
    for a, b in itertools.product(range(step + 1), repeat=2):
        if a + b <= step:
            yield (a / step, b / step, (step - a - b) / step)


def tune(train: pd.DataFrame, val: pd.DataFrame) -> tuple[Config, list[dict]]:
    """Grid search on the validation window only, maximising NDCG@10."""
    trials = []
    for neighbours, half_life, days in itertools.product((50, 200), (None, 180, 60), (30, 90)):
        model = Recommender(Config(neighbours, half_life, days)).fit(train)
        ev = Evaluation(model, val)
        for weights in weight_grid():
            model.config = replace(model.config, weights=weights)
            summary, _ = ev.run("hybrid")
            trials.append({"neighbours": neighbours, "half_life_days": half_life,
                           "popularity_days": days, "weights": weights, "ndcg": ev.ndcg("hybrid")})
        print(f"tuned neighbours={neighbours} half_life={half_life} days={days}", flush=True)
    best = max(trials, key=lambda t: t["ndcg"])
    config = Config(best["neighbours"], best["half_life_days"], best["popularity_days"], best["weights"])
    return config, trials


def main() -> None:
    df = load_transactions()
    train, val, test = temporal_split(df)
    config, trials = tune(train, val)

    past = pd.concat([train, val])
    start = time.perf_counter()
    model = Recommender(config).fit(past)
    fit_seconds = time.perf_counter() - start

    discovery = Evaluation(model, test)
    results, per_user = {}, {}
    for method in METHODS:
        results[method], per_user[method] = discovery.run(method)

    # The cap is chosen on validation data; test figures are reported only.
    val_trade_off = cap_trade_off(Evaluation(Recommender(config).fit(train), val))
    cap = choose_cap(val_trade_off)
    test_trade_off = cap_trade_off(discovery)

    # Including repeat purchases, compare with simply re-showing past purchases.
    everything = Evaluation(model, test, new_items_only=False)
    repeat = {m: everything.run(m)[0] for m in METHODS}
    past_only = everything.history.toarray() + 1e-4 * everything.parts["popularity"]
    repeat["buy_again"] = everything.measure(everything.top_k(past_only))[0]

    orders = past.groupby("customer_id")["invoice"].nunique().reindex(discovery.customers)
    groups = {"1 past order": orders == 1, "2-4 past orders": orders.between(2, 4),
              "5+ past orders": orders >= 5}
    country = past.groupby("customer_id")["country"].last().reindex(discovery.customers)
    groups["UK customers"] = country == "United Kingdom"
    groups["Non-UK customers"] = country != "United Kingdom"
    segments = {name: {"customers": int(mask.sum()),
                       "popularity_ndcg": float(per_user["popularity"]["ndcg"][mask].mean()),
                       "hybrid_ndcg": float(per_user["hybrid"]["ndcg"][mask].mean())}
                for name, mask in groups.items()}

    sample = discovery.customers[:200]
    timings = []
    for customer in sample:
        start = time.perf_counter()
        model.recommend(model.customer_history(customer), 8)
        timings.append((time.perf_counter() - start) * 1000)

    test_customers = set(test["customer_id"])
    best_val = {}
    for trial in trials:
        cf, content, pop = trial["weights"]
        label = {(1, 0, 0): "collaborative", (0, 1, 0): "content", (0, 0, 1): "popularity"}.get(
            (cf, content, pop), "hybrid")
        best_val[label] = max(best_val.get(label, 0), trial["ndcg"])

    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps({
        "split": {
            "train_end": str(train["date"].max().date()),
            "validation_end": str(val["date"].max().date()),
            "test_end": str(test["date"].max().date()),
            "evaluated_customers": len(discovery.customers),
            "test_customers": len(test_customers),
            "cold_start_customers": len(test_customers - set(model.customer_index)),
            "test_rows_with_unseen_product": float((~test["item_id"].isin(model.index)).mean()),
            "catalogue_size": len(model.item_ids),
        },
        "k": K,
        "config": asdict(config),
        "validation_best_ndcg": best_val,
        "test": results,
        "hybrid_vs_popularity_ndcg": bootstrap_difference(per_user["hybrid"]["ndcg"], per_user["popularity"]["ndcg"]),
        "hybrid_vs_collaborative_ndcg": bootstrap_difference(per_user["hybrid"]["ndcg"], per_user["collaborative"]["ndcg"]),
        "category_cap": cap,
        "category_cap_validation": val_trade_off,
        "category_cap_test": test_trade_off,
        "including_repeat_purchases": repeat,
        "segments": segments,
        "performance": {"fit_seconds": fit_seconds,
                        "latency_ms_p50": float(np.percentile(timings, 50)),
                        "latency_ms_p95": float(np.percentile(timings, 95))},
    }, indent=2), encoding="utf-8")
    print(RESULTS.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
