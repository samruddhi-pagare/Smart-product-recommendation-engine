"""HTTP recommendation service around the existing recommender.

    BRIGHTNEST_API_KEYS=<key>[,<key>]  python -m src.service

Ranking is the same as the demo's. The service adds access keys, input checks,
a rate limit, a stock and margin feed, and an optional variety filter.
"""
from __future__ import annotations

import csv
import hashlib
import hmac
import json
import math
import os
import re
import threading
import time
from collections import deque
from pathlib import Path

from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

from src.data_processing import ROOT, load_transactions
from src.event_store import EVENTS, LABEL, EventStore, StoreFull
from src.recommendation import Config, Recommender

RESULTS = ROOT / "reports" / "evaluation_results.json"
MAX_BODY = 20_000          # bytes
MAX_ITEMS = 100            # per basket, viewed or dismissed list
MAX_LIMIT = 50
MIN_KEY_LENGTH = 16
MAX_FAILURES = 30          # wrong keys per minute from one address before it is blocked
# With variety on, a product whose name is this similar to one already chosen is
# moved to the back. Set by eye; its effect on accuracy has not been measured.
VARIETY_SIMILARITY = 0.25
PER_FAMILY = 2


class BadRequest(ValueError):
    pass


class Feed:
    """Optional CSV of item_id, in_stock (yes/no) and margin, re-read when it changes.

    Products missing from the file stay available. A file that cannot be read
    keeps the last good copy and is reported by /health.
    """

    def __init__(self, path: Path | None):
        self.path, self.mtime, self.out_of_stock, self.margin, self.error = path, None, set(), {}, None
        self._lock = threading.Lock()
        if path:
            self.refresh()
            if self.error:
                raise ValueError(f"Catalogue feed: {self.error}")

    def refresh(self) -> None:
        if not self.path:
            return
        with self._lock:
            try:
                mtime = self.path.stat().st_mtime_ns
                if mtime == self.mtime:
                    return
                out, margin = set(), {}
                with self.path.open(newline="", encoding="utf-8-sig") as handle:
                    for row in csv.DictReader(handle):
                        item = row["item_id"].strip().upper()
                        stock = row["in_stock"].strip().lower()
                        if stock not in ("yes", "no"):
                            raise ValueError(f"in_stock must be yes or no, got {stock!r} for {item}")
                        if stock == "no":
                            out.add(item)
                        if (row.get("margin") or "").strip():
                            margin[item] = float(row["margin"])
                self.out_of_stock, self.margin, self.mtime, self.error = out, margin, mtime, None
            except (OSError, KeyError, ValueError, AttributeError) as problem:
                self.error = f"{type(problem).__name__}: {problem}"

    def excluded(self, item_ids, min_margin: float | None = None) -> set[str]:
        """Products to leave out. A margin floor also drops products with no known margin."""
        self.refresh()
        out = set(self.out_of_stock)
        if min_margin is not None:
            out |= {i for i in item_ids if self.margin.get(i, -math.inf) < min_margin}
        return out


def vary(model: Recommender, cards: list[dict], limit: int) -> list[dict]:
    """Allow at most PER_FAMILY products with near-identical names near the top."""
    chosen, spare = [], []
    for card in cards:
        row = model.content_sim[model.index[card["item_id"]]]
        alike = sum(row[0, model.index[c["item_id"]]] >= VARIETY_SIMILARITY for c in chosen)
        (chosen if alike < PER_FAMILY else spare).append(card)
    return (chosen + spare)[:limit]


def _strings(body: dict, name: str) -> list[str]:
    value = body.get(name, [])
    if not isinstance(value, list) or len(value) > MAX_ITEMS or not all(isinstance(v, str) for v in value):
        raise BadRequest(f"{name} must be a list of up to {MAX_ITEMS} product codes")
    return [v.strip().upper() for v in value]


def _number(value, name: str) -> float | None:
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        raise BadRequest(f"{name} must be a number") from None
    if isinstance(value, bool) or not math.isfinite(number):
        raise BadRequest(f"{name} must be a number")
    return number


def _limit(value) -> int:
    if isinstance(value, str) and re.fullmatch(r"[0-9]{1,3}", value):
        value = int(value)
    if type(value) is not int or not 1 <= value <= MAX_LIMIT:
        raise BadRequest(f"limit must be a whole number from 1 to {MAX_LIMIT}")
    return value


def _flag(body: dict, name: str, default: bool) -> bool:
    value = body.get(name, default)
    if type(value) is not bool:
        raise BadRequest(f"{name} must be true or false")
    return value


def recommendations(model: Recommender, feed: Feed, body: dict, category_cap=None) -> dict:
    known = {"customer_id", "basket", "viewed", "dismissed", "limit", "categories",
             "max_price", "min_margin", "personalise", "variety"}
    if not isinstance(body, dict) or set(body) - known:
        raise BadRequest(f"Send a JSON object using only: {', '.join(sorted(known))}")
    basket, viewed, dismissed = (_strings(body, k) for k in ("basket", "viewed", "dismissed"))
    customer = body.get("customer_id")
    if customer is not None and type(customer) is not int:
        raise BadRequest("customer_id must be a whole number")
    categories = body.get("categories")
    if categories is not None and not (isinstance(categories, list) and all(isinstance(c, str) for c in categories)):
        raise BadRequest("categories must be a list of names")
    limit = _limit(body.get("limit", 8))
    personalise, variety = _flag(body, "personalise", True), _flag(body, "variety", False)

    history = model.history_vector([])
    if personalise:
        if customer is not None:
            history = model.customer_history(customer)
        history = model.session_history(history, viewed, basket)
    cards = model.recommend(
        history, n=limit * 5 if variety else limit, categories=categories or None,
        max_price=_number(body.get("max_price"), "max_price"), max_per_category=category_cap,
        exclude=[*basket, *feed.excluded(model.item_ids, _number(body.get("min_margin"), "min_margin"))],
        dismissed=dismissed, viewed=viewed if personalise else (), basket=basket if personalise else ())
    return {"personalised": bool(history.nnz), "items": vary(model, cards, limit) if variety else cards}


def record(model: Recommender, store: EventStore, body: dict) -> dict:
    known = {"session", "event", "item_ids", "surface"}
    if not isinstance(body, dict) or set(body) - known:
        raise BadRequest(f"Send a JSON object using only: {', '.join(sorted(known))}")
    session, event, surface = body.get("session"), body.get("event"), body.get("surface", "main")
    for name, value in (("session", session), ("surface", surface)):
        if not isinstance(value, str) or not LABEL.fullmatch(value):
            raise BadRequest(f"{name} must be 1 to 64 letters, numbers, - or _")
    if event not in EVENTS:
        raise BadRequest(f"event must be one of: {', '.join(EVENTS)}")
    items = _strings(body, "item_ids")
    if not items or any(i not in model.index for i in items):
        raise BadRequest("item_ids must list at least one known product")
    return {"recorded": store.add(session, event, items, surface)}


class SafeHeaders:
    """Stop caching and type guessing; over HTTPS, tell clients to stay on HTTPS."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        async def add(message):
            if message["type"] == "http.response.start":
                extra = [(b"cache-control", b"no-store"), (b"x-content-type-options", b"nosniff")]
                if scope.get("scheme") == "https":
                    extra.append((b"strict-transport-security", b"max-age=31536000"))
                message["headers"] = [*message["headers"], *extra]
            await send(message)

        await self.app(scope, receive, add if scope["type"] == "http" else send)


def create_app(model: Recommender, keys: list[str], feed: Feed | None = None,
               rate_limit: int = 600, category_cap=None, store: EventStore | None = None) -> Starlette:
    if not keys or any(len(k) < MIN_KEY_LENGTH for k in keys):
        raise ValueError(f"Set at least one API key of {MIN_KEY_LENGTH} or more characters")
    feed = feed or Feed(None)
    digests = [hashlib.sha256(k.encode()).digest() for k in keys]
    recent: list[deque] = [deque() for _ in keys]
    failures: dict[str, deque] = {}

    def error(status: int, message: str) -> JSONResponse:
        return JSONResponse({"error": message}, status_code=status)

    def check(request: Request) -> JSONResponse | None:
        now = time.monotonic()
        address = request.client.host if request.client else ""
        missed = failures.get(address, ())
        while missed and now - missed[0] > 60:
            missed.popleft()
        if len(missed) >= MAX_FAILURES:
            return error(429, "Too many wrong keys; retry within a minute")
        given = hashlib.sha256(request.headers.get("x-api-key", "").encode()).digest()
        matches = [hmac.compare_digest(given, digest) for digest in digests]
        if not any(matches):
            if len(failures) >= 10_000:  # bound the memory a scan can use
                failures.clear()
            failures.setdefault(address, deque()).append(now)
            return error(401, "Missing or wrong X-API-Key")
        calls = recent[matches.index(True)]
        while calls and now - calls[0] > 60:
            calls.popleft()
        if len(calls) >= rate_limit:
            return error(429, "Rate limit reached; retry within a minute")
        calls.append(now)
        return None

    async def health(request: Request):
        feed.refresh()
        return JSONResponse({"status": "degraded" if feed.error else "ok", "products": len(model.item_ids),
                             "data_as_of": str(model.as_of.date()), "catalogue_error": bool(feed.error)})

    async def with_body(request: Request, handle):
        if refused := check(request):
            return refused
        raw = bytearray()
        async for chunk in request.stream():
            raw += chunk
            if len(raw) > MAX_BODY:
                return error(413, "Request is too large")
        try:
            body = json.loads(raw or b"{}")
            return JSONResponse(await run_in_threadpool(handle, body))
        except StoreFull:
            return error(507, "Event storage is full")
        except BadRequest as problem:
            return error(400, str(problem))
        except (ValueError, RecursionError):
            return error(400, "Body must be valid JSON")

    async def recommend(request: Request):
        return await with_body(request, lambda body: recommendations(model, feed, body, category_cap))

    async def add_events(request: Request):
        return await with_body(request, lambda body: record(model, store, body))

    async def event_summary(request: Request):
        if refused := check(request):
            return refused
        return JSONResponse({"surfaces": await run_in_threadpool(store.summary)})

    async def similar(request: Request):
        if refused := check(request):
            return refused
        item = request.path_params["item_id"].upper()
        if item not in model.index:
            return error(404, "Unknown product")
        try:
            limit = _limit(request.query_params.get("limit", 4))
        except BadRequest as problem:
            return error(400, str(problem))
        blocked = feed.excluded(model.item_ids)
        cards = await run_in_threadpool(model.similar, item, limit + len(blocked))
        return JSONResponse({"items": [c for c in cards if c["item_id"] not in blocked][:limit]})

    async def trending(request: Request):
        if refused := check(request):
            return refused
        try:
            limit = _limit(request.query_params.get("limit", 8))
        except BadRequest as problem:
            return error(400, str(problem))
        blocked = feed.excluded(model.item_ids)
        cards = await run_in_threadpool(model.trending, limit + len(blocked))
        return JSONResponse({"items": [c for c in cards if c["item_id"] not in blocked][:limit]})

    routes = [
        Route("/health", health),
        Route("/v1/recommendations", recommend, methods=["POST"]),
        Route("/v1/products/{item_id}/similar", similar),
        Route("/v1/trending", trending),
    ]
    if store:
        routes += [Route("/v1/events", add_events, methods=["POST"]),
                   Route("/v1/events/summary", event_summary)]
    return Starlette(routes=routes, middleware=[Middleware(SafeHeaders)])


def load_model() -> tuple[Recommender, int | None]:
    """The configuration the evaluation chose, fitted on all transactions."""
    config, cap = Config(), None
    if RESULTS.exists():
        saved = json.loads(RESULTS.read_text(encoding="utf-8"))["config"]
        config = Config(**{**saved, "weights": tuple(saved["weights"])})
        cap = saved.get("category_cap")
    return Recommender(config).fit(load_transactions()), cap


def server_options(env) -> dict:
    """Where to listen and how. Refuses to send keys unencrypted beyond this machine by accident."""
    host = env.get("BRIGHTNEST_HOST") or "127.0.0.1"
    cert, key = env.get("BRIGHTNEST_TLS_CERT"), env.get("BRIGHTNEST_TLS_KEY")
    if bool(cert) != bool(key):
        raise SystemExit("Set both BRIGHTNEST_TLS_CERT and BRIGHTNEST_TLS_KEY, or neither")
    if not cert and host not in ("127.0.0.1", "localhost", "::1") and env.get("BRIGHTNEST_ALLOW_HTTP") != "yes":
        raise SystemExit("Refusing plain HTTP on a network address: set the TLS files, or "
                         "BRIGHTNEST_ALLOW_HTTP=yes if a proxy in front handles HTTPS")
    options = {"host": host, "port": int(env.get("BRIGHTNEST_PORT") or 8600), "server_header": False,
               "limit_concurrency": 200, "timeout_keep_alive": 5}
    if cert:
        options.update(ssl_certfile=cert, ssl_keyfile=key)
    return options


def main() -> None:
    import uvicorn

    keys = [k.strip() for k in os.environ.get("BRIGHTNEST_API_KEYS", "").split(",") if k.strip()]
    if not keys:
        raise SystemExit("Set BRIGHTNEST_API_KEYS before starting the service")
    path = os.environ.get("BRIGHTNEST_CATALOGUE")
    options = server_options(os.environ)  # fail before the slow model load
    events = ROOT / (os.environ.get("BRIGHTNEST_SERVICE_EVENTS") or "data/service_events.db")
    model, cap = load_model()
    app = create_app(model, keys, Feed(ROOT / path if path else None),
                     int(os.environ.get("BRIGHTNEST_RATE_LIMIT") or 600), cap, EventStore(events))
    uvicorn.run(app, **options)


if __name__ == "__main__":
    main()
