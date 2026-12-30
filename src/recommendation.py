"""Popularity, content-based, item-item collaborative and hybrid recommenders."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import TfidfVectorizer

from src.data_processing import catalogue

METHODS = ("popularity", "content", "collaborative", "hybrid")
# A basket item counts double: chosen by src.session_eval under a rule written beforehand.
# Views are not in the dataset, so they keep the weight of 1.
BASKET_WEIGHT = 2.0
# Experimental only: its cost was measured, its benefit cannot be with this data.
DISMISS_PENALTY = 0.25


@dataclass(frozen=True)
class Config:
    neighbours: int = 100                 # similar items kept per item
    half_life_days: float | None = 180    # recency decay of purchase history
    popularity_days: int = 30             # window for popularity and trending
    weights: tuple[float, float, float] = (0.6, 0.2, 0.2)  # collaborative, content, popularity


def _top_k(matrix: np.ndarray, k: int) -> sparse.csr_matrix:
    """Zero the diagonal and keep the k largest values in every row."""
    np.fill_diagonal(matrix, 0.0)
    k = min(k, matrix.shape[1] - 1)
    if k < 1:
        return sparse.csr_matrix(matrix.shape)
    cols = np.argpartition(-matrix, k - 1, axis=1)[:, :k]
    rows = np.repeat(np.arange(matrix.shape[0]), k)
    out = sparse.csr_matrix((matrix[rows, cols.ravel()], (rows, cols.ravel())), shape=matrix.shape)
    out.eliminate_zeros()
    return out


def _scale_rows(scores: np.ndarray) -> np.ndarray:
    peak = scores.max(axis=1, keepdims=True)
    return np.divide(scores, peak, out=np.zeros_like(scores), where=peak > 0)


class Recommender:
    """Fit on past transactions only, then score any purchase history."""

    def __init__(self, config: Config = Config()):
        self.config = config

    def fit(self, transactions: pd.DataFrame) -> "Recommender":
        cfg = self.config
        self.items = catalogue(transactions)
        self.item_ids = self.items.index.to_numpy()
        self.index = {item: i for i, item in enumerate(self.item_ids)}
        self.as_of = transactions["date"].max()

        last = (transactions.groupby(["customer_id", "item_id"])["date"].max().reset_index())
        self.customers = np.sort(last["customer_id"].unique())
        self.customer_index = {c: i for i, c in enumerate(self.customers)}
        rows = last["customer_id"].map(self.customer_index).to_numpy()
        cols = last["item_id"].map(self.index).to_numpy()
        if cfg.half_life_days:
            age = (self.as_of - last["date"]).dt.days.to_numpy()
            values = 0.5 ** (age / cfg.half_life_days)
        else:
            values = np.ones(len(last))
        shape = (len(self.customers), len(self.item_ids))
        self.history = sparse.csr_matrix((values, (rows, cols)), shape=shape, dtype=np.float32)

        # Item-item cosine similarity over "who bought it".
        bought = sparse.csr_matrix((np.ones(len(last), np.float32), (rows, cols)), shape=shape)
        norms = np.sqrt(np.asarray(bought.sum(axis=0)).ravel())
        norms[norms == 0] = 1
        unit = bought @ sparse.diags(1 / norms)
        self.cf_sim = _top_k((unit.T @ unit).toarray().astype(np.float32), cfg.neighbours)

        # Content similarity over product names (TF-IDF, words and word pairs).
        tfidf = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
        self.text = tfidf.fit_transform(self.items["name"])
        self.content_sim = _top_k((self.text @ self.text.T).toarray().astype(np.float32), cfg.neighbours)

        # Popularity: distinct buyers in the latest window.
        window = pd.Timedelta(days=cfg.popularity_days)
        recent = transactions[transactions["date"] > self.as_of - window]
        previous = transactions[(transactions["date"] <= self.as_of - window)
                                & (transactions["date"] > self.as_of - 2 * window)]
        buyers = recent.groupby("item_id")["customer_id"].nunique()
        before = previous.groupby("item_id")["customer_id"].nunique()
        self.recent_buyers = buyers.reindex(self.item_ids, fill_value=0).to_numpy(np.float32)
        self.previous_buyers = before.reindex(self.item_ids, fill_value=0).to_numpy(np.float32)
        self.popularity = self.recent_buyers / max(self.recent_buyers.max(), 1)
        # Lifetime share of customers, used for the novelty metric.
        self.item_reach = np.asarray(bought.sum(axis=0)).ravel() / len(self.customers)
        return self

    # ------------------------------------------------------------------ scoring
    def components(self, history: sparse.csr_matrix) -> dict[str, np.ndarray]:
        """Scores in [0, 1] for each signal; `history` is (users x items)."""
        n = history.shape[0]
        return {
            "collaborative": _scale_rows((history @ self.cf_sim).toarray()),
            "content": _scale_rows((history @ self.content_sim).toarray()),
            "popularity": np.tile(self.popularity, (n, 1)),
        }

    def scores(self, history: sparse.csr_matrix, method: str = "hybrid",
               parts: dict[str, np.ndarray] | None = None) -> np.ndarray:
        if method not in METHODS:
            raise ValueError(f"Unknown method: {method}")
        parts = parts or self.components(history)
        popular = parts["popularity"]
        if method == "popularity":
            return popular.copy()
        if method == "hybrid":
            cf, content, pop = self.config.weights
            return cf * parts["collaborative"] + content * parts["content"] + pop * popular
        # A tiny popularity term breaks ties and fills lists with no neighbours.
        return parts[method] + 1e-4 * popular

    def history_vector(self, item_ids: list[str]) -> sparse.csr_matrix:
        cols = [self.index[i] for i in dict.fromkeys(item_ids) if i in self.index]
        data = np.ones(len(cols), np.float32)
        return sparse.csr_matrix((data, ([0] * len(cols), cols)), shape=(1, len(self.item_ids)))

    def session_history(self, history: sparse.csr_matrix, viewed: list[str],
                        basket: list[str]) -> sparse.csr_matrix:
        """Purchase history plus what the shopper has viewed or put in the basket."""
        for items, weight in ((viewed, 1.0), (basket, BASKET_WEIGHT)):
            if items:
                history = history.maximum(self.history_vector(items) * weight).tocsr()
        return history

    def customer_history(self, customer_id: int) -> sparse.csr_matrix:
        row = self.customer_index.get(customer_id)
        if row is None:
            return sparse.csr_matrix((1, len(self.item_ids)), dtype=np.float32)
        return self.history[row]

    # ---------------------------------------------------------- product surface
    def _allowed(self, categories=None, max_price=None) -> np.ndarray:
        allowed = np.ones(len(self.item_ids), bool)
        if categories:
            allowed &= self.items["category"].isin(categories).to_numpy()
        if max_price is not None:
            allowed &= (self.items["price"] <= max_price).to_numpy()
        return allowed

    def recommend(self, history: sparse.csr_matrix, n: int = 8, method: str = "hybrid",
                  exclude_seen: bool = True, categories=None, max_price=None,
                  max_per_category: int | None = None, exclude=(), dismissed=(),
                  viewed=(), basket=()) -> list[dict]:
        """Ranked products with a plain-language reason taken from the top signal.

        `exclude` is never shown; `dismissed` also pushes down similarly named products;
        `viewed` and `basket` only make the reason say where a product came from.
        """
        parts = self.components(history)
        if history.nnz == 0:
            method = "popularity"  # cold start
        score = self.scores(history, method, parts)[0].astype(float)
        for item in dismissed:
            if item in self.index:
                score -= DISMISS_PENALTY * self.content_sim[self.index[item]].toarray()[0]
        allowed = self._allowed(categories, max_price)
        allowed[[self.index[i] for i in (*exclude, *dismissed) if i in self.index]] = False
        if exclude_seen:
            allowed[history.indices] = False
        score[~allowed] = -np.inf
        order = np.argsort(-score, kind="stable")
        if max_per_category:
            order = self._cap(order[np.isfinite(score[order])][:max(50, n)], max_per_category)
        order = order[:n]
        origin = {i: "which you viewed" for i in viewed}
        origin.update({i: "in your basket" for i in basket})
        return [self._card(i, history, method, parts, origin) for i in order if np.isfinite(score[i])]

    def _cap(self, order: np.ndarray, limit: int) -> list[int]:
        """Move products over the per-category limit to the back of the list."""
        chosen, spare, seen = [], [], {}
        for i in order:
            category = self.items["category"].iloc[i]
            seen[category] = seen.get(category, 0) + 1
            (chosen if seen[category] <= limit else spare).append(i)
        return chosen + spare

    def buy_again(self, history: sparse.csr_matrix, n: int = 4, categories=None,
                  max_price=None, exclude=()) -> list[dict]:
        """The customer's own products, most recently bought first."""
        weight = history.toarray()[0]
        weight[~self._allowed(categories, max_price)] = 0
        weight[[self.index[i] for i in exclude if i in self.index]] = 0
        order = np.argsort(-(weight + 1e-4 * self.popularity * (weight > 0)), kind="stable")[:n]
        return [{"item_id": self.item_ids[i], "name": self.items["name"].iloc[i],
                 "price": float(self.items["price"].iloc[i]), "category": self.items["category"].iloc[i],
                 "reason": "You have bought this before"} for i in order if weight[i] > 0]

    def _card(self, i: int, history: sparse.csr_matrix, method: str,
              parts: dict[str, np.ndarray], origin: dict[str, str]) -> dict:
        row = self.items.iloc[i]
        return {"item_id": self.item_ids[i], "name": row["name"], "price": float(row["price"]),
                "category": row["category"], "reason": self._reason(i, history, method, parts, origin)}

    def _reason(self, i: int, history: sparse.csr_matrix, method: str, parts, origin) -> str:
        weights = dict(zip(("collaborative", "content", "popularity"), self.config.weights))
        if method == "hybrid":
            share = {name: weights[name] * parts[name][0, i] for name in weights}
        else:
            share = {name: float(name == method) * parts[name][0, i] for name in weights}
        signal = max(share, key=share.get)
        if signal == "popularity" or history.nnz == 0 or share[signal] <= 0:
            return f"Popular with shoppers in the last {self.config.popularity_days} days"
        sim = self.cf_sim if signal == "collaborative" else self.content_sim
        links = sim[history.indices, i].toarray().ravel() * history.data
        nearest = history.indices[int(np.argmax(links))]
        source = self.items["name"].iloc[nearest].title()
        where = origin.get(self.item_ids[nearest])
        if signal == "collaborative":
            return f"Often bought by people who bought {source}" + (f", {where}" if where else "")
        return f"Similar to {source}, {where or 'from your history'}"

    def similar(self, item_id: str, n: int = 4) -> list[dict]:
        """Related products for a product page (content + co-purchase)."""
        i = self.index[item_id]
        content = self.content_sim[i].toarray().ravel()
        co = self.cf_sim[i].toarray().ravel()
        co = co / co.max() if co.max() > 0 else co
        score = 0.5 * content + 0.5 * co
        score[i] = 0
        out = []
        for j in np.argsort(-score, kind="stable")[:n]:
            if score[j] <= 0:
                break
            reason = ("Similar product name and style" if content[j] >= co[j]
                      else "Often bought by the same shoppers")
            row = self.items.iloc[j]
            out.append({"item_id": self.item_ids[j], "name": row["name"], "price": float(row["price"]),
                        "category": row["category"], "reason": reason})
        return out

    def trending(self, n: int = 8, min_buyers: int = 15, categories=None, max_price=None) -> list[dict]:
        """Products whose buyer count grew fastest against the previous window."""
        growth = (self.recent_buyers + 5) / (self.previous_buyers + 5)
        allowed = self._allowed(categories, max_price) & (self.recent_buyers >= min_buyers)
        growth = np.where(allowed, growth, -np.inf)
        out = []
        for i in np.argsort(-growth, kind="stable")[:n]:
            if not np.isfinite(growth[i]):
                break
            row = self.items.iloc[i]
            out.append({
                "item_id": self.item_ids[i], "name": row["name"], "price": float(row["price"]),
                "category": row["category"],
                "reason": f"{int(self.recent_buyers[i])} buyers in {self.config.popularity_days} days, "
                          f"up from {int(self.previous_buyers[i])}",
            })
        return out
