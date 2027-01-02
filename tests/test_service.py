"""The HTTP service, run for real on a local port with a small hand-made catalogue."""
import json
import os
import shutil
import socket
import ssl
import subprocess
import threading
import time
import urllib.error
import urllib.request

import pandas as pd
import pytest
import uvicorn

from src.event_store import EventStore
from src.recommendation import Config, Recommender
from src.service import Feed, create_app, server_options, vary

KEY = "test-key-not-a-secret-0001"
NAMES = {"10001": "RED HOT WATER BOTTLE", "10002": "BLUE HOT WATER BOTTLE",
         "10003": "PINK HOT WATER BOTTLE", "10004": "GREEN HOT WATER BOTTLE",
         "20001": "GARDEN LANTERN", "30001": "SPACEBOY LUNCH BOX"}


@pytest.fixture(scope="module")
def model():
    rows = [(f"i{c}-{item}", item, name, 1, pd.Timestamp("2011-01-01") + pd.Timedelta(days=c), 2.0 + n, c)
            for c in range(1, 7) for n, (item, name) in enumerate(NAMES.items()) if (c + n) % 3]
    frame = pd.DataFrame(rows, columns=["invoice", "item_id", "description", "quantity", "date",
                                        "price", "customer_id"])
    return Recommender(Config()).fit(frame)


def serve(app, **tls):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error", **tls))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    while not server.started:
        time.sleep(0.01)
    return server, thread, f"http://127.0.0.1:{port}"


def call(url, body=None, key=KEY, raw=None):
    data = raw if raw is not None else None if body is None else json.dumps(body).encode()
    request = urllib.request.Request(url, data=data, headers={"X-API-Key": key} if key else {})
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return response.status, json.load(response)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


@pytest.fixture()
def service(model, tmp_path):
    path = tmp_path / "feed.csv"
    path.write_text("item_id,in_stock,margin\n20001,no,1.0\n30001,yes,5.0\n", encoding="utf-8")
    server, thread, url = serve(create_app(model, [KEY], Feed(path)))
    yield url, path
    server.should_exit = True
    thread.join()


def test_health_is_open_and_everything_else_needs_a_key(service):
    url, _ = service
    assert call(url + "/health", key=None)[0] == 200
    assert call(url + "/v1/trending", key=None)[0] == 401
    assert call(url + "/v1/trending", key="wrong-key-of-enough-length")[0] == 401
    assert call(url + "/v1/recommendations", {}, key=None)[0] == 401


def test_out_of_stock_basket_and_margin_are_respected(service):
    url, _ = service
    status, body = call(url + "/v1/recommendations", {"basket": ["10001"], "limit": 10})
    ids = [i["item_id"] for i in body["items"]]
    assert status == 200 and body["personalised"] and ids
    assert "20001" not in ids and "10001" not in ids
    ids = [i["item_id"] for i in call(url + "/v1/recommendations", {"min_margin": 2})[1]["items"]]
    assert ids == ["30001"]
    assert "20001" not in [i["item_id"] for i in call(url + "/v1/products/10001/similar")[1]["items"]]


def test_feed_is_reread_and_a_broken_file_keeps_the_last_good_one(service):
    url, path = service
    time.sleep(0.05)
    path.write_text("item_id,in_stock\n10002,no\n", encoding="utf-8")
    assert "10002" not in [i["item_id"] for i in call(url + "/v1/recommendations", {"limit": 10})[1]["items"]]
    time.sleep(0.05)
    path.write_text("item_id,in_stock\n10002,maybe\n", encoding="utf-8")
    assert call(url + "/health")[1]["status"] == "degraded"
    assert "10002" not in [i["item_id"] for i in call(url + "/v1/recommendations", {"limit": 10})[1]["items"]]


def test_opting_out_ignores_history(service):
    url, _ = service
    body = call(url + "/v1/recommendations", {"customer_id": 1, "basket": ["10001"], "personalise": False})[1]
    assert body["personalised"] is False


@pytest.mark.parametrize("payload", [{"limit": 0}, {"limit": 999}, {"limit": True}, {"basket": "10001"},
                                     {"customer_id": "1"}, {"max_price": "cheap"}, {"unknown": 1},
                                     {"variety": "yes"}, []])
def test_bad_input_is_refused(service, payload):
    assert call(service[0] + "/v1/recommendations", payload)[0] == 400


def test_bad_json_large_bodies_and_unknown_products(service):
    url, _ = service
    assert call(url + "/v1/recommendations", raw=b"{not json")[0] == 400
    assert call(url + "/v1/recommendations", raw=b" " * 30_000)[0] == 413
    assert call(url + "/v1/products/99999/similar")[0] == 404


def test_rate_limit_and_weak_keys(model):
    with pytest.raises(ValueError):
        create_app(model, ["short"])
    with pytest.raises(ValueError):
        create_app(model, [])
    server, thread, url = serve(create_app(model, [KEY], rate_limit=2))
    assert [call(url + "/v1/trending")[0] for _ in range(3)] == [200, 200, 429]
    server.should_exit = True
    thread.join()


def test_variety_moves_near_identical_products_back(model):
    cards = [{"item_id": i} for i in ("10001", "10002", "10003", "20001", "30001")]
    assert [c["item_id"] for c in vary(model, cards, 4)] == ["10001", "10002", "20001", "30001"]


@pytest.fixture()
def tracked(model, tmp_path):
    store = EventStore(tmp_path / "events.db")
    server, thread, url = serve(create_app(model, [KEY], store=store))
    yield url, store
    server.should_exit = True
    thread.join()


def test_events_are_stored_and_summarised(tracked):
    url, _ = tracked
    for event, items in (("impression", ["10001", "10002"]), ("click", ["10001"]), ("purchase", ["10001"])):
        assert call(url + "/v1/events", {"session": "s1", "event": event, "item_ids": items})[0] == 200
    row = call(url + "/v1/events/summary")[1]["surfaces"][0]
    assert (row["impression"], row["ctr"], row["purchase_rate"]) == (2, 0.5, 0.5)
    assert call(url + "/v1/events/summary", key=None)[0] == 401


@pytest.mark.parametrize("change", [{"event": "refund"}, {"session": "a b"}, {"session": "x' OR 1=1"},
                                    {"item_ids": []}, {"item_ids": ["99999"]}, {"surface": "<b>"},
                                    {"customer_id": 1}])
def test_bad_events_are_refused(tracked, change):
    url, store = tracked
    body = {"session": "s1", "event": "click", "item_ids": ["10001"], **change}
    assert call(url + "/v1/events", body)[0] == 400
    assert store.summary() == []


def test_full_event_store_refuses_more(model, tmp_path):
    server, thread, url = serve(create_app(model, [KEY], store=EventStore(tmp_path / "e.db", max_bytes=1)))
    assert call(url + "/v1/events", {"session": "s", "event": "click", "item_ids": ["10001"]})[0] == 507
    server.should_exit = True
    thread.join()


def test_hostile_numbers_do_not_crash(service):
    url, _ = service
    assert call(url + "/v1/recommendations", raw=b'{"max_price":1' + b"0" * 400 + b"}")[0] == 400
    for limit in ("9" * 5000, "%C2%B2", "-1", "1.5"):
        assert call(url + "/v1/trending?limit=" + limit)[0] == 400


def test_wrong_keys_are_throttled(service):
    url, _ = service
    codes = [call(url + "/v1/trending", key=f"wrong-key-number-{n:04}")[0] for n in range(35)]
    assert codes[:30] == [401] * 30 and set(codes[30:]) == {429}


def test_plain_http_is_refused_beyond_this_machine():
    assert "ssl_certfile" not in server_options({})
    for env in ({"BRIGHTNEST_HOST": "0.0.0.0"}, {"BRIGHTNEST_TLS_CERT": "a.crt"}):
        with pytest.raises(SystemExit):
            server_options(env)
    assert server_options({"BRIGHTNEST_HOST": "0.0.0.0", "BRIGHTNEST_ALLOW_HTTP": "yes"})
    secure = server_options({"BRIGHTNEST_HOST": "0.0.0.0", "BRIGHTNEST_TLS_CERT": "a", "BRIGHTNEST_TLS_KEY": "b"})
    assert (secure["ssl_certfile"], secure["ssl_keyfile"]) == ("a", "b")


@pytest.mark.skipif(not shutil.which("openssl"), reason="openssl is needed to make a test certificate")
def test_https_works_and_a_strange_certificate_is_not_trusted(model, tmp_path):
    cert, key = tmp_path / "t.crt", tmp_path / "t.key"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                    "-subj", "/CN=localhost", "-addext", "subjectAltName=IP:127.0.0.1",
                    "-keyout", str(key), "-out", str(cert)],
                   check=True, capture_output=True, env={**os.environ, "MSYS_NO_PATHCONV": "1"})
    server, thread, url = serve(create_app(model, [KEY]), ssl_certfile=str(cert), ssl_keyfile=str(key))
    url = url.replace("http:", "https:")
    with urllib.request.urlopen(url + "/health", context=ssl.create_default_context(cafile=cert)) as response:
        assert response.status == 200 and response.headers["strict-transport-security"]
    with pytest.raises(urllib.error.URLError):
        urllib.request.urlopen(url + "/health", context=ssl.create_default_context())
    server.should_exit = True
    thread.join()
