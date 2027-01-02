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

It listens on `http://127.0.0.1:8600`, or `https` when a certificate is set, and needs the processed data (see the README setup).

| Setting | Meaning | Default |
|---|---|---|
| `BRIGHTNEST_API_KEYS` | Comma-separated keys, 16 characters or more. Required | none |
| `BRIGHTNEST_CATALOGUE` | Stock and margin CSV, path from the project folder | none |
| `BRIGHTNEST_RATE_LIMIT` | Requests per minute per key | 600 |
| `BRIGHTNEST_HOST`, `BRIGHTNEST_PORT` | Where to listen | `127.0.0.1`, `8600` |
| `BRIGHTNEST_TLS_CERT`, `BRIGHTNEST_TLS_KEY` | Certificate and private key files; serves HTTPS | none |
| `BRIGHTNEST_ALLOW_HTTP` | `yes` allows plain HTTP on a network address, only behind an HTTPS proxy | none |
| `BRIGHTNEST_SERVICE_EVENTS` | File for reported events | `data/service_events.db` |

## Endpoints
All except `/health` need the `X-API-Key` header.

| Endpoint | Returns |
|---|---|
| `GET /health` | Status, product count, date of the newest sale |
| `POST /v1/recommendations` | Ranked products with a reason for each |
| `GET /v1/products/{id}/similar?limit=4` | Related products |
| `GET /v1/trending?limit=8` | Fastest-growing products |
| `POST /v1/events` | Records what the shop showed or what a shopper did |
| `GET /v1/events/summary` | Counts and rates per surface |

Fields for `/v1/recommendations`, all optional: `customer_id`, `basket`, `viewed`, `dismissed`, `limit` (1 to 50), `categories`, `max_price`, `min_margin`, `personalise`, `variety`.

```json
{"basket": ["22423"], "limit": 6, "personalise": true, "variety": false}
```

## Click tracking
The shop reports events; the service cannot see them by itself.

```json
{"session": "a1b2c3", "event": "impression", "item_ids": ["22423", "84879"], "surface": "main"}
```

Events are `impression`, `click`, `add_to_basket`, `purchase` and `hide`. No customer ID is accepted; `session` should be a random value, not an account or email. Events go to their own file, capped at 500 MB, and never mix with demo or pilot data. The rates are events divided by items shown. They do not show cause, and this is not an A/B test.

## HTTPS
Set both certificate settings. Use a certificate from a recognised authority for a real site. For a local trial, make a temporary one with OpenSSL (callers must be told to trust it):

```bash
openssl req -x509 -newkey rsa:2048 -nodes -days 30 -subj "/CN=localhost" -addext "subjectAltName=IP:127.0.0.1,DNS:localhost" -keyout tls.key -out tls.crt
```

Never commit the key file. The service refuses plain HTTP on a network address unless you allow it.

## Stock and margin
A CSV with `item_id,in_stock,margin` ([example](../examples/catalogue_feed.csv), made-up values). It is re-read when it changes. Out-of-stock products are never returned. Products missing from the file stay available. `min_margin` drops products below it, and those with no margin. A broken file keeps the last good copy and `/health` reports `degraded`. Margin filters results; it does not change ranking.

## Variety
`"variety": true` allows at most two products with similar names near the top. It is **off by default**, and its effect on accuracy or shoppers has not been measured. It compares names only, so it can also separate unrelated products that share words such as "assorted colour".

## Load test
`python scripts/loadtest.py`, on one laptop, with the load generator on the same machine, one server process:

| Concurrent callers | Requests | Failed | Per second | Median | 95th percentile |
|---|---|---|---|---|---|
| 1 | 500 | 0 | 76 | 8 ms | 31 ms |
| 10 | 1,000 | 0 | 160 | 59 ms | 78 ms |
| 50 | 1,000 | 0 | 162 | 288 ms | 374 ms |

Throughput levels off near 160 requests a second over plain HTTP; HTTPS was not load tested. These are short runs, not a capacity or endurance test.

## Container (untested)
Docker was not available, so the [Dockerfile](../Dockerfile) has not been built or run.

```powershell
docker build -t brightnest .
```

```powershell
docker run -p 127.0.0.1:8600:8600 -e BRIGHTNEST_API_KEYS=$env:BRIGHTNEST_API_KEYS -v "${PWD}\data\processed:/app/data/processed:ro" brightnest
```

## Security self check
Done by the assistant that wrote the code, so **it is not an independent review**.

| Check | Result |
|---|---|
| Hostile requests over HTTPS (injection text, huge numbers, deep or oversized bodies, path tricks) | Three crashed the service; fixed and tested |
| Repeated wrong keys | Were unlimited; now blocked after 30 a minute per address |
| Response headers | Were missing; now no caching, no type guessing, and HSTS over HTTPS |
| TLS 1.1 and plain HTTP to the HTTPS port | Refused |
| Keys in server log; private keys in Git history | None found |
| 48 installed packages against the OSV database | Two have advisories, below |

Open: `pip` 26.1.2 (installer only; fixed in 26.2, run `python -m pip install --upgrade pip`). `pillow` 13.0.0 (used by Streamlit, not by this service or its code; no fixed version was listed). Versions in `requirements.txt` are minimums, not pinned.

## Before real use
- **Certificate.** A real domain needs a certificate from a recognised authority, and renewal.
- **Shared address.** Behind a proxy all callers look like one address, so one caller's wrong keys can block the others for a minute.
- **Access.** A key can request recommendations for any `customer_id`, which reveals something about past purchases. Call it only from your own server, never from a browser.
- **Keys and limits.** No rotation or per-customer permissions. The rate limit is per process and resets on restart.
- **Data.** Loaded once at start; restart to pick up new sales. The bundled data ends in 2011.
- **Events.** Anyone with a key can report events, so counts are only as honest as the caller.
- **Security review.** Get an independent one. Slow requests, concurrency attacks and the demo app were not tested.
