"""Do session signals help, and what does a dismissal penalty cost? Run: python -m src.session_eval

Session signal test: in each later order, one product is treated as "just added
to the basket" and the other new products in the same order are the target.
This uses real orders, but a basket item is not a view or a "like", and items in
one order are not listed in the order they were picked.

Decision rule, written before the first run:
* The signal weight is chosen on window F1.
* The app's weight (1.0) changes only if the chosen weight beats 1.0 by at least
  5% NDCG@10 on both F2 and F3.

Dismissal check: there is no dislike data. One suggested product that the
customer did not buy is treated as dismissed. This measures what the penalty
costs and how much it changes a list. It cannot show that shoppers prefer it.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import sparse

from src.backtest import window
from src.data_processing import ROOT, load_transactions
from src.evaluation import RESULTS as EVALUATION
from src.evaluation import ranking_metrics
from src.recommendation import Config, Recommender

RESULTS = ROOT / "reports" / "session_signal_results.json"
WEIGHTS = (0.25, 0.5, 1.0, 2.0)
PENALTIES = (0.25, 0.5, 1.0)
K = 10


def app_config() -> Config:
    saved = json.loads(EVALUATION.read_text(encoding="utf-8"))["config"]
    return Config(**{**saved, "weights": tuple(saved["weights"])})


def cases(model: Recommender, future: pd.DataFrame, seed: int = 7) -> list[tuple]:
    """(customer, signal item, target items) from each customer's first usable order."""
    rng = np.random.default_rng(seed)
    out = []
    ordered = future.sort_values(["customer_id", "date", "invoice", "item_id"])
    for customer, orders in ordered.groupby("customer_id", sort=True):
        owned = set(model.customer_history(customer).indices)
        for _, order in orders.groupby("invoice", sort=False):
            new = sorted({model.index[i] for i in order["item_id"] if i in model.index} - owned)
            if len(new) >= 2:
                signal = int(rng.choice(new))
                out.append((customer, signal, set(new) - {signal}))
                break
    return out


def score(model: Recommender, history: sparse.csr_matrix, exclude: list[np.ndarray],
          method: str = "hybrid", batch: int = 500) -> list[list[int]]:
    """Top-K lists for many histories, never showing excluded products."""
    lists: list[list[int]] = []
    for start in range(0, history.shape[0], batch):
        rows = history[start:start + batch]
        scores = model.scores(rows, method)
        for n in range(rows.shape[0]):
            scores[n, exclude[start + n]] = -np.inf
        top = np.argsort(-scores, axis=1, kind="stable")[:, :K]
        lists.extend(top.tolist())
    return lists


def mean_metrics(model: Recommender, lists: list[list[int]], truths: list[set[int]]) -> dict:
    out = pd.DataFrame([ranking_metrics(a, b) for a, b in zip(lists, truths)]).mean().to_dict()
    diversity = []
    for row in lists:  # 1 - mean name similarity within a list
        sim = (model.text[row] @ model.text[row].T).toarray()
        diversity.append(1 - (sim.sum() - np.trace(sim)) / (len(row) * (len(row) - 1)))
    out["diversity"] = float(np.mean(diversity))
    out["coverage"] = len({i for row in lists for i in row}) / len(model.item_ids)
    return out


def signal_test(model: Recommender, future: pd.DataFrame) -> dict:
    everyone = cases(model, future)
    out = {}
    for group, returning in (("returning", True), ("new", False)):
        subset = [c for c in everyone if (c[0] in model.customer_index) == returning]
        if not subset:
            continue
        past = sparse.vstack([model.customer_history(c) for c, _, _ in subset]).tocsr()
        basket = sparse.vstack([model.history_vector([model.item_ids[s]]) for _, s, _ in subset]).tocsr()
        truths = [t for _, _, t in subset]
        exclude = [np.union1d(model.customer_history(c).indices, [s]) for c, s, _ in subset]
        result = {"customers": len(subset),
                  "popularity": mean_metrics(model, score(model, past, exclude, "popularity"), truths)}
        if returning:
            result["history only"] = mean_metrics(model, score(model, past, exclude), truths)
        for weight in WEIGHTS if returning else (1.0,):  # one item and no history: weight cannot matter
            combined = past.maximum(basket * weight).tocsr()
            result[f"signal weight {weight}"] = mean_metrics(model, score(model, combined, exclude), truths)
        out[group] = result
    return out


def dismissal_test(model: Recommender, future: pd.DataFrame, seed: int = 11) -> dict:
    rng = np.random.default_rng(seed)
    bought = future[future["customer_id"].isin(model.customer_index)].groupby("customer_id")["item_id"].agg(set)
    rows = {p: [] for p in (0.0, *PENALTIES)}
    changed = {p: [] for p in PENALTIES}
    for customer, items in bought.items():
        history = model.customer_history(customer)
        truth = {model.index[i] for i in items if i in model.index} - set(history.indices)
        if not truth:
            continue
        base = model.scores(history)[0]
        base[history.indices] = -np.inf
        top = np.argsort(-base, kind="stable")[:K]
        missed = [i for i in top if i not in truth]
        if not missed:
            continue
        dismissed = int(rng.choice(missed))
        closeness = model.content_sim[dismissed].toarray()[0]
        hidden_only = None
        for penalty in (0.0, *PENALTIES):
            adjusted = base - penalty * closeness
            adjusted[dismissed] = -np.inf
            ranked = np.argsort(-adjusted, kind="stable")[:K].tolist()
            rows[penalty].append(ranking_metrics(ranked, truth)["ndcg"])
            if penalty:
                changed[penalty].append(len(set(ranked) - set(hidden_only)) / K)
            else:
                hidden_only = ranked
    return {"customers": len(rows[0.0]), "hide only": float(np.mean(rows[0.0])),
            **{f"penalty {p}": {"ndcg": float(np.mean(rows[p])),
                                "share of list replaced": float(np.mean(changed[p]))} for p in PENALTIES}}


def main() -> None:
    df = load_transactions()
    out = {}
    for name, k in (("F1", 1), ("F2", 2), ("F3", 3), ("F0", 0)):
        past, future = window(df, k)
        model = Recommender(app_config()).fit(past)
        out[name] = {"window": [str(future["date"].min().date()), str(future["date"].max().date())],
                     "signal": signal_test(model, future), "dismissal": dismissal_test(model, future)}
        print(name, "done", flush=True)
    chosen = max(WEIGHTS, key=lambda w: out["F1"]["signal"]["returning"][f"signal weight {w}"]["ndcg"])

    def gain(fold: str) -> float:
        table = out[fold]["signal"]["returning"]
        return table[f"signal weight {chosen}"]["ndcg"] / table["signal weight 1.0"]["ndcg"] - 1

    out["decision"] = {"weight chosen on F1": chosen, "gain over 1.0 on F2": gain("F2"),
                       "gain over 1.0 on F3": gain("F3"),
                       "change app weight": chosen != 1.0 and gain("F2") >= 0.05 and gain("F3") >= 0.05}
    RESULTS.write_text(json.dumps(out, indent=2), encoding="utf-8")
    for name in ("F1", "F2", "F3", "F0"):
        for group, table in out[name]["signal"].items():
            print(name, group, table["customers"],
                  {k: round(v["ndcg"], 4) for k, v in table.items() if k != "customers"})
        print(name, "dismissal", json.dumps(out[name]["dismissal"]))
    print(out["decision"])


if __name__ == "__main__":
    main()
