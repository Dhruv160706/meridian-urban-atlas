import json
import os
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE_URL = os.environ.get("TEST_BASE_URL", "http://127.0.0.1:8766")

def call(path, method="GET", payload=None, raw=False):
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = Request(BASE_URL + path, data=data, method=method, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=120) as response:
            body = response.read()
            return response.status, body if raw else json.loads(body.decode("utf-8"))
    except HTTPError as exc:
        body = exc.read()
        return exc.code, body if raw else json.loads(body.decode("utf-8"))

def get(route, params=None):
    return call(route + ("?" + urlencode(params) if params else ""))[1]

def write(route, method, payload):
    return call(route, method, payload)
