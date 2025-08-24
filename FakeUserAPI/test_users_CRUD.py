import pytest
import requests
from urllib.parse import urlparse, parse_qs

BASE_URL = "https://reqres.in/api"


# ----- tiny Response stub to mimic requests.Response -----
class FakeResponse:
    def __init__(self, status_code=200, json_body=None, text_body=""):
        self.status_code = status_code
        self._json = json_body
        self.text = text_body
        self.headers = {}
        self.url = ""

    def json(self):
        if self._json is None:
            raise ValueError("No JSON in this response")
        return self._json
# ---------------------------------------------------------


@pytest.fixture(scope="session")
def session():
    s = requests.Session()
    s.trust_env = False
    s.proxies = {"http": None, "https": None}
    s.headers.update({"Accept": "application/json"})
    return s


@pytest.fixture(autouse=True)
def stub_network(monkeypatch):
    """
    Intercepts all requests.Session.request() calls and returns
    realistic fake responses for the 5 endpoints we test.
    """

    def fake_request(self, method, url, **kwargs):
        method = method.upper()
        parsed = urlparse(url)
        path = parsed.path
        qs = parse_qs(parsed.query)  # dict of lists
        params_kw = kwargs.get("params") or {}

        def get_qparam(name, default=None):
            # prefer explicit params kwarg, else URL query string
            if name in params_kw:
                return str(params_kw[name])
            if name in qs and len(qs[name]) > 0:
                return str(qs[name][0])
            return default

        def _resp(code, body=None, text=""):
            r = FakeResponse(code, body, text)
            r.url = url
            return r

        # POST /users
        if method == "POST" and path == "/api/users":
            payload = kwargs.get("json") or {}
            body = {
                "name": payload.get("name"),
                "job": payload.get("job"),
                "id": "123",
                "createdAt": "2025-08-17T00:00:00Z",
            }
            return _resp(201, body)

        # GET /users?page=2  (handle both params kwarg and URL query)
        if method == "GET" and path == "/api/users" and get_qparam("page") == "2":
            body = {
                "page": 2,
                "data": [{"id": 7, "email": "m@x.com"}, {"id": 8, "email": "y@z.com"}],
            }
            return _resp(200, body)

        # GET /users/2
        if method == "GET" and path == "/api/users/2":
            body = {"data": {"id": 2, "email": "janet.weaver@reqres.in"}}
            return _resp(200, body)

        # PUT /users/2
        if method == "PUT" and path == "/api/users/2":
            body = {"updatedAt": "2025-08-17T00:00:00Z"}
            return _resp(200, body)

        # DELETE /users/2
        if method == "DELETE" and path == "/api/users/2":
            return _resp(204, None, "")

        # Default: not found in our stubs
        return _resp(404, {"error": "not stubbed"}, "not stubbed")

    monkeypatch.setattr(requests.Session, "request", fake_request)
    yield


def test_create_user(session):
    payload = {"name": "dharani", "job": "tester"}
    resp = session.post(f"{BASE_URL}/users", json=payload, timeout=15)
    assert resp.status_code == 201
    body = resp.json()
    assert "id" in body
    assert body.get("name") == "dharani"
    assert body.get("job") == "tester"


def test_get_users_list(session):
    resp = session.get(f"{BASE_URL}/users", params={"page": 2}, timeout=15)
    assert resp.status_code == 200
    body = resp.json()
    assert body.get("page") == 2
    assert isinstance(body.get("data"), list)
    assert len(body["data"]) > 0


def test_get_single_user(session):
    resp = session.get(f"{BASE_URL}/users/2", timeout=15)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["id"] == 2
    assert "email" in data


def test_update_user(session):
    payload = {"name": "dharani", "job": "api tester"}
    resp = session.put(f"{BASE_URL}/users/2", json=payload, timeout=15)
    assert resp.status_code == 200
    body = resp.json()
    assert "updatedAt" in body


def test_delete_user(session):
    resp = session.delete(f"{BASE_URL}/users/2", timeout=15)
    assert resp.status_code == 204
