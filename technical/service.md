# Recommendation Service

An HTTP service around the same recommender as the demo, for a shop to call from its own site.

**Status: a working prototype.** It has run on one laptop. It has not run in production, in a container or behind a real shop.

## Start it

```powershell
$env:BRIGHTNEST_API_KEYS = [guid]::NewGuid().ToString("N")
```

```powershell
.venv\Scripts\python -m src.service
```

It listens on `http://127.0.0.1:8600` and needs the processed data (see the README setup).

| Setting | Meaning | Default |
|---|---|---|
| `BRIGHTNEST_API_KEYS` | Comma-separated keys, 16 characters or more. Required | none |
| `BRIGHTNEST_CATALOGUE` | Stock and margin CSV, path from the project folder | none |
| `BRIGHTNEST_RATE_LIMIT` | Requests per minute per key | 600 |
| `BRIGHTNEST_HOST`, `BRIGHTNEST_PORT` | Where to listen | `127.0.0.1`, `8600` |

## Endpoints
All except `/health` need the `X-API-Key` header.

| Endpoint | Returns |
|---|---|
| `GET /health` | Status, product count, date of the newest sale |
| `POST /v1/recommendations` | Ranked products with a reason for each |
| `GET /v1/products/{id}/similar?limit=4` | Related products |
| `GET /v1/trending?limit=8` | Fastest-growing products |

Fields for `/v1/recommendations`, all optional: `customer_id`, `basket`, `viewed`, `dismissed`, `limit` (1 to 50), `categories`, `max_price`, `min_margin`, `personalise`, `variety`.

```json
{"basket": ["22423"], "limit": 6, "personalise": true, "variety": false}
```

## Stock and margin
A CSV with `item_id,in_stock,margin` ([example](../examples/catalogue_feed.csv), made-up values). It is re-read when it changes. Out-of-stock products are never returned. Products missing from the file stay available. `min_margin` drops products below it, and those with no margin. A broken file keeps the last good copy and `/health` reports `degraded`. Margin filters results; it does not change ranking.

## Variety
`"variety": true` allows at most two products with similar names near the top. It is **off by default**, and its effect on accuracy or shoppers has not been measured. It compares names only, so it can also separate unrelated products that share words such as "assorted colour".

## Load test
`python scripts/loadtest.py`, on one laptop, with the load generator on the same machine, one server process:

| Concurrent callers | Requests | Failed | Per second | Median | 95th percentile |
|---|---|---|---|---|---|
| 1 | 500 | 0 | 56 | 11 ms | 33 ms |
| 10 | 1,000 | 0 | 124 | 77 ms | 112 ms |
| 50 | 1,000 | 0 | 110 | 441 ms | 558 ms |

Throughput levels off near 120 requests a second. These are short runs, not a capacity or endurance test.

## Container (untested)
Docker was not available, so the [Dockerfile](../Dockerfile) has not been built or run.

```powershell
docker build -t brightnest .
```

```powershell
docker run -p 127.0.0.1:8600:8600 -e BRIGHTNEST_API_KEYS=$env:BRIGHTNEST_API_KEYS -v "${PWD}\data\processed:/app/data/processed:ro" brightnest
```

## Before real use
- **TLS.** Put a proxy in front. Keys travel in plain text without it.
- **Access.** A key can request recommendations for any `customer_id`, which reveals something about past purchases. Call it only from your own server, never from a browser.
- **Keys and limits.** No rotation or per-customer permissions. The rate limit is per process and resets on restart.
- **Data.** Loaded once at start; restart to pick up new sales. The bundled data ends in 2011.
- **Events.** The service records no clicks or outcomes, so it cannot measure its own effect.
- **Security review.** None has been done.
