#!/usr/bin/env python3
import http.cookiejar
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"


def make_opener():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def get(opener, path):
    try:
        return opener.open(BASE + path)
    except urllib.error.HTTPError as e:
        return e


def post_form(opener, path, data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(
        BASE + path,
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        return opener.open(req)
    except urllib.error.HTTPError as e:
        return e


def post_json(opener, path, payload):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        BASE + path,
        data=body,
        headers={"Content-Type": "application/json"},
    )
    try:
        return opener.open(req)
    except urllib.error.HTTPError as e:
        return e


def main():
    print("== smoke test ==")

    anon = make_opener()
    r = get(anon, "/login")
    print("GET /login anonymous:", r.status)
    assert r.status == 200

    user_client = make_opener()

    r = post_form(user_client, "/login", {"username": "analyst", "password": "wrongpass"})
    print("POST /login invalid:", r.status)
    assert r.status == 401

    r = post_form(user_client, "/login", {"username": "analyst", "password": "AnalystPass123!"})
    print("POST /login valid user final:", r.status, r.url)
    assert r.status == 200
    assert r.url.endswith("/dashboard")

    r = post_json(
        user_client,
        "/predict",
        {
            "content": "https://github.com/fastapi/fastapi",
            "content_type": "url",
        },
    )
    data = json.loads(r.read())
    print("POST /predict safe URL:", data["verdict"], data["confidence"])
    assert data["verdict"] == "safe"

    start = time.perf_counter()
    r = post_json(
        user_client,
        "/predict",
        {
            "content": "http://secure-login-account.xyz/verify?user=bank&password=update",
            "content_type": "url",
        },
    )
    elapsed = time.perf_counter() - start
    data = json.loads(r.read())

    print(
        "POST /predict phishing URL:",
        data["verdict"],
        data["confidence"],
        f"latency={elapsed:.3f}s",
    )

    assert data["verdict"] == "phishing"
    assert elapsed < 1.0

    r = get(user_client, "/admin")
    print("GET /admin as normal user:", r.status)
    assert r.status == 403

    admin_client = make_opener()
    r = post_form(admin_client, "/login", {"username": "admin", "password": "AdminPass123!"})
    print("POST /login admin final:", r.status, r.url)
    assert r.status == 200

    r = get(admin_client, "/admin")
    html = r.read().decode()
    print("GET /admin as admin:", r.status)
    assert r.status == 200

    assert "secure-login-account.xyz" in html
    print("admin page contains test scan: True")

    print("== smoke test passed ==")


if __name__ == "__main__":
    main()