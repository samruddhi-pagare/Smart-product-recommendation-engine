"""Business KPIs from transactions, customer preferences and local demo events.

Recommendation CTR and conversion cannot be computed from the transaction data
(it has no impressions). They are computed only from events this demo records.
"""
from __future__ import annotations

import os
import sqlite3
from contextlib import closing
from pathlib import Path

import numpy as np
import pandas as pd

from src.data_processing import ROOT

# A usability pilot sets BRIGHTNEST_EVENTS_DB so its events never mix with test clicks.
EVENTS_DB = ROOT / (os.environ.get("BRIGHTNEST_EVENTS_DB") or "data/events.db")
EVENT_TYPES = ("impression", "click", "add_to_basket", "hide")


def business_kpis(df: pd.DataFrame) -> dict[str, float]:
    revenue = df["quantity"] * df["price"]
    order_value = revenue.groupby(df["invoice"]).sum()
    orders = df.groupby("customer_id")["invoice"].nunique()
    return {
        "revenue": float(revenue.sum()),
        "orders": int(order_value.size),
        "customers": int(orders.size),
        "average_order_value": float(order_value.mean()),
        "median_order_value": float(order_value.median()),
        "repeat_customer_rate": float((orders > 1).mean()),
        "products_per_order": float(df.groupby("invoice")["item_id"].nunique().mean()),
    }


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    frame = df.assign(revenue=df["quantity"] * df["price"], month=df["date"].dt.to_period("M").dt.to_timestamp())
    return (frame.groupby("month")
            .agg(revenue=("revenue", "sum"), orders=("invoice", "nunique"), customers=("customer_id", "nunique"))
            .reset_index())


def revenue_concentration(df: pd.DataFrame, top_share: float = 0.1) -> float:
    """Share of revenue earned by the best-selling `top_share` of products."""
    by_item = (df["quantity"] * df["price"]).groupby(df["item_id"]).sum().sort_values(ascending=False)
    n = max(1, int(round(len(by_item) * top_share)))
    return float(by_item.iloc[:n].sum() / by_item.sum())


def customer_preferences(df: pd.DataFrame, items: pd.DataFrame, customer_id: int) -> dict:
    own = df[df["customer_id"] == customer_id]
    if own.empty:
        return {"orders": 0, "category_mix": pd.Series(dtype=float), "typical_price": None, "top_products": []}
    category = own["item_id"].map(items["category"])
    return {
        "orders": int(own["invoice"].nunique()),
        "category_mix": category.value_counts(normalize=True),
        "typical_price": float(own["price"].median()),
        "top_products": [str(items["name"].get(i, i)) for i in own["item_id"].value_counts().head(5).index],
    }


def revenue_test_size(df: pd.DataFrame, relative_lift: float, days: int = 90) -> dict:
    """Customers per arm needed to detect a change in revenue per active customer."""
    recent = df[df["date"] > df["date"].max() - pd.Timedelta(days=days)]
    spend = (recent["quantity"] * recent["price"]).groupby(recent["customer_id"]).sum()
    variation = float(spend.std() / spend.mean())
    z = 1.959964 + 0.841621  # 5% two-sided significance, 80% power
    return {"customers": int(spend.size), "mean": float(spend.mean()), "median": float(spend.median()),
            "variation": variation, "per_group": int(np.ceil(2 * (z * variation / relative_lift) ** 2))}


def _connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute("CREATE TABLE IF NOT EXISTS events ("
                "ts TEXT DEFAULT CURRENT_TIMESTAMP, session TEXT, variant TEXT, "
                "surface TEXT, item_id TEXT, event TEXT)")
    existing = {row[1] for row in con.execute("PRAGMA table_info(events)")}
    for column, kind in (("unit", "TEXT"), ("source", "TEXT"), ("eligible", "INTEGER")):
        if column not in existing:  # databases created before assignment existed
            con.execute(f"ALTER TABLE events ADD COLUMN {column} {kind}")
    return con


def log_events(session: str, variant: str, surface: str, item_ids: list[str], event: str,
               path: Path = EVENTS_DB, *, unit: str = "", source: str = "preview",
               eligible: bool = False) -> None:
    if event not in EVENT_TYPES:
        raise ValueError(f"Unknown event: {event}")
    with closing(_connect(path)) as con, con:
        con.executemany(
            "INSERT INTO events (session, variant, surface, item_id, event, unit, source, eligible) "
            "VALUES (?,?,?,?,?,?,?,?)",
            [(session, variant, surface, item, event, unit, source, int(eligible)) for item in item_ids])


def funnel(path: Path = EVENTS_DB) -> pd.DataFrame:
    """Impressions, clicks, basket adds, dismissals and rates for each surface."""
    with closing(_connect(path)) as con:
        events = pd.read_sql("SELECT surface, event FROM events", con)
    if events.empty:
        return pd.DataFrame(columns=["surface", *EVENT_TYPES, "ctr", "add_rate"])
    table = (events.groupby(["surface", "event"]).size().unstack(fill_value=0)
             .reindex(columns=list(EVENT_TYPES), fill_value=0))
    table["ctr"] = table["click"] / table["impression"].where(table["impression"] > 0)
    table["add_rate"] = table["add_to_basket"] / table["impression"].where(table["impression"] > 0)
    table.columns.name = None
    return table.reset_index()


def unit_events(unit: str, path: Path = EVENTS_DB) -> dict[str, int]:
    """Event counts for one shopper, so a moderator can check attribution."""
    with closing(_connect(path)) as con:
        return dict(con.execute("SELECT event, COUNT(*) FROM events WHERE unit = ? GROUP BY event", (unit,)))


def experiment_summary(path: Path = EVENTS_DB) -> pd.DataFrame:
    """Per arm: eligible users who saw the main shelf, and who clicked, added or dismissed."""
    with closing(_connect(path)) as con:
        events = pd.read_sql("SELECT unit, variant, event FROM events WHERE source = 'experiment' "
                             "AND eligible = 1 AND surface = 'main'", con)
    rows = []
    for variant in ("A", "B"):
        arm = events[events["variant"] == variant]
        exposed = set(arm.loc[arm["event"] == "impression", "unit"])
        did = {event: set(arm.loc[arm["event"] == event, "unit"]) & exposed
               for event in ("click", "add_to_basket", "hide")}
        rate = lambda event: len(did[event]) / len(exposed) if exposed else None
        rows.append({"variant": variant, "exposed_users": len(exposed), "clicked_users": len(did["click"]),
                     "click_rate": rate("click"), "add_rate": rate("add_to_basket"),
                     "hide_rate": rate("hide")})
    return pd.DataFrame(rows)
