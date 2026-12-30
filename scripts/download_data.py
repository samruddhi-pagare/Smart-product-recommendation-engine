"""Download UCI Online Retail II (CC BY 4.0, D. Chen, doi:10.24432/C5CG6D)."""
from pathlib import Path
from urllib.request import urlretrieve

URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
TARGET = Path(__file__).resolve().parents[1] / "data" / "raw" / "online_retail_ii.zip"

if __name__ == "__main__":
    if TARGET.exists():
        print(f"Already downloaded: {TARGET}")
    else:
        TARGET.parent.mkdir(parents=True, exist_ok=True)
        partial = TARGET.with_suffix(".part")
        urlretrieve(URL, partial)
        partial.replace(TARGET)
        print(f"Saved {TARGET}")
