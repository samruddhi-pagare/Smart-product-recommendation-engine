"""Load, clean and describe the UCI Online Retail II transactions.

Run `python -m src.data_processing` after `python scripts/download_data.py`.
"""
from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_ZIP = ROOT / "data" / "raw" / "online_retail_ii.zip"
PROCESSED = ROOT / "data" / "processed" / "transactions.csv.gz"
PROFILE = ROOT / "reports" / "data_profile.json"

# Real products use a 5-digit code with an optional letter suffix. Postage,
# fees, manual adjustments and test rows use other codes.
PRODUCT_CODE = re.compile(r"^\d{5}[A-Z]*$")

# The dataset has no category field. These keyword rules derive one from the
# product name. Order matters: the first match wins.
CATEGORY_RULES: list[tuple[str, str]] = [
    ("Christmas & Seasonal", r"CHRISTMAS|XMAS|ADVENT|EASTER|HALLOWEEN|SANTA|REINDEER|SNOW"),
    ("Bags & Accessories", r"\bBAG\b|\bBAGS\b|PURSE|WALLET|UMBRELLA|NECKLACE|BRACELET|EARRING|\bRING\b|SCARF|LUGGAGE|PASSPORT"),
    ("Lighting & Candles", r"LIGHT|LANTERN|CANDLE|LAMP|T-LIGHT|INCENSE"),
    ("Kitchen & Dining", r"MUG|CUP|PLATE|BOWL|TEAPOT|\bTEA\b|COFFEE|CAKE|BAKING|JAR|BOTTLE|LUNCH|CUTLERY|SPOON|GLASS|NAPKIN|APRON|KITCHEN|JUG|TRAY|TIN|COASTER"),
    ("Stationery & Gift Wrap", r"CARD|WRAP|NOTEBOOK|PENCIL|\bPEN\b|STICKER|PAPER|TAPE|JOURNAL|STAMP|CHALK|RIBBON|TAG"),
    ("Toys & Games", r"TOY|GAME|PUZZLE|DOLL|CHILD|KIDS|SKITTLE|SPACEBOY|DOLLY|PLAY|CRAYON"),
    ("Garden & Outdoors", r"GARDEN|PLANT|FLOWER POT|BIRD|WATERING|PICNIC|PARASOL|SEED"),
    ("Home Decor", r"FRAME|SIGN|HOOK|CLOCK|CUSHION|MIRROR|HEART|DOORMAT|DOOR|BOX|HOLDER|DRAWER|CABINET|WALL|VASE|DECORATION|STORAGE|BUNTING|HANGING"),
]
OTHER_CATEGORY = "Other Gifts"


def categorise(name: str) -> str:
    text = str(name).upper()
    for category, pattern in CATEGORY_RULES:
        if re.search(pattern, text):
            return category
    return OTHER_CATEGORY


def load_raw(path: Path = RAW_ZIP) -> pd.DataFrame:
    """Read both yearly sheets of the workbook inside the downloaded zip."""
    if not path.exists():
        raise FileNotFoundError(f"{path} not found. Run: python scripts/download_data.py")
    with zipfile.ZipFile(path) as archive:
        workbook = next(n for n in archive.namelist() if n.endswith(".xlsx"))
        with archive.open(workbook) as handle:
            sheets = pd.read_excel(handle, sheet_name=None, dtype={"Invoice": str, "StockCode": str})
    return pd.concat(sheets.values(), ignore_index=True)


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Keep identified, completed product purchases. Returns data and a removal log."""
    df = raw.rename(columns={
        "Invoice": "invoice", "StockCode": "item_id", "Description": "description",
        "Quantity": "quantity", "InvoiceDate": "date", "Price": "price",
        "Customer ID": "customer_id", "Country": "country",
    })
    log = {"raw_rows": len(df)}

    def keep(mask: pd.Series, label: str) -> None:
        nonlocal df
        log[label] = int((~mask).sum())
        df = df[mask]

    keep(~df.duplicated(), "removed_exact_duplicates")
    keep(df["customer_id"].notna(), "removed_missing_customer_id")
    keep(~df["invoice"].astype(str).str.startswith("C"), "removed_cancellations")
    keep((df["quantity"] > 0) & (df["price"] > 0), "removed_non_positive_qty_or_price")
    codes = df["item_id"].astype(str).str.strip().str.upper()
    df = df.assign(item_id=codes)
    keep(df["item_id"].str.match(PRODUCT_CODE), "removed_non_product_codes")
    keep(df["description"].notna(), "removed_missing_description")

    df = df.assign(
        customer_id=df["customer_id"].astype(int),
        description=df["description"].astype(str).str.strip(),
        date=pd.to_datetime(df["date"]),
    )
    log["clean_rows"] = len(df)
    return df.sort_values("date").reset_index(drop=True), log


def catalogue(transactions: pd.DataFrame) -> pd.DataFrame:
    """One row per product: name, latest median price and derived category."""
    names = (transactions.groupby("item_id")["description"]
             .agg(lambda s: s.value_counts().index[0]))
    price = (transactions.groupby("item_id").tail(50)
             .groupby("item_id")["price"].median())
    items = pd.DataFrame({"name": names, "price": price}).sort_index()
    items["category"] = items["name"].map(categorise)
    items.index.name = "item_id"
    return items


def load_transactions() -> pd.DataFrame:
    if not PROCESSED.exists():
        build()
    return pd.read_csv(PROCESSED, parse_dates=["date"],
                       dtype={"item_id": str, "invoice": str})


def profile(df: pd.DataFrame, log: dict[str, int]) -> dict:
    orders = df.groupby("customer_id")["invoice"].nunique()
    items = catalogue(df)
    pairs = len(df[["customer_id", "item_id"]].drop_duplicates())
    return {
        "cleaning_log": log,
        "date_min": str(df["date"].min().date()),
        "date_max": str(df["date"].max().date()),
        "customers": int(df["customer_id"].nunique()),
        "products": int(df["item_id"].nunique()),
        "orders": int(df["invoice"].nunique()),
        "countries": int(df["country"].nunique()),
        "uk_row_share": float((df["country"] == "United Kingdom").mean()),
        "matrix_density": pairs / (df["customer_id"].nunique() * df["item_id"].nunique()),
        "median_orders_per_customer": float(orders.median()),
        "single_order_customer_share": float((orders == 1).mean()),
        "category_product_counts": items["category"].value_counts().to_dict(),
    }


def build() -> None:
    df, log = clean(load_raw())
    PROCESSED.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(PROCESSED, index=False)
    PROFILE.parent.mkdir(parents=True, exist_ok=True)
    PROFILE.write_text(json.dumps(profile(df, log), indent=2), encoding="utf-8")


if __name__ == "__main__":
    build()
    print(PROFILE.read_text(encoding="utf-8"))
