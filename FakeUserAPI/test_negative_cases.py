import os
import pytest
import requests
from urllib.parse import urlparse

BASE_URL = "https://reqres.in/api"


for k in ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy"):
    os.environ.pop(k, None)
os.environ["NO_PROXY"] = "reqres.in,.reqres.in,localhost,127.0.0.1"


@pytest.fixture(autouse=True)
def stub_reqres(monkeypatch):
    """
    Intercept requests.Session.request so tests don't touch the internet.
    Only stubs the endpoints used in this file:
      - POST /api/users
      - GET  /api/users/999
    """

    class FakeResponse:
        def __init__(self, status_code, json_body=None, text=""):
            self.status_code = status_code
            self._json = json_body
            self.text = text
            self.headers = {}
            self.url = ""

        def json(self):
            if self._json is None:
                raise ValueError("No JSON body")
            return self._json

    def fake_request(self, method, url, **kwargs):
        method = method.upper()
        path = urlparse(url).path

        # POST /users (missing "job" is allowed by ReqRes; return 201 with an id)
        if method == "POST" and path == "/api/users":
            payload = kwargs.get("json") or {}
            body = {"id": "123", **payload}
            r = FakeResponse(201, body)
            r.url = url
            return r

        # GET /users/999 -> not found
        if method == "GET" and path == "/api/users/999":
            r = FakeResponse(404, {"error": "user not found"}, "user not found")
            r.url = url
            return r

        # Anything else -> 404 (not stubbed)
        r = FakeResponse(404, {"error": "not stubbed"}, "not stubbed")
        r.url = url
        return r

    # Patch for duration of each test
    monkeypatch.setattr(requests.Session, "request", fake_request)
    yield  # auto-unpatch after


def test_create_user_missing_field():
    payload = {"name": "sai"}  # no 'job' on purpose
    response = requests.post(f"{BASE_URL}/users", json=payload, timeout=10)
    assert response.status_code == 201
    body = response.json()
    assert "id" in body
    assert body["name"] == "sai"
    # optional: confirm 'job' wasn't required
    assert "job" not in body or body.get("job") in (None, "")


def test_get_non_existent_user():
    response = requests.get(f"{BASE_URL}/users/999", timeout=10)
    assert response.status_code == 404
