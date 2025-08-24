
import os, pytest, requests

# (optional) neutralize proxies
for k in ("HTTP_PROXY","HTTPS_PROXY","http_proxy","https_proxy"):
    os.environ.pop(k, None)
os.environ["NO_PROXY"] = "reqres.in,.reqres.in,localhost,127.0.0.1"

@pytest.fixture(scope="session")
def base_url():
    return "https://reqres.in/api"

@pytest.fixture(scope="session")
def session():
    s = requests.Session()
    s.trust_env = False
    s.proxies = {"http": None, "https": None}
    s.headers.update({"Accept": "application/json"})
    return s

@pytest.fixture
def create_user_payload():
    return {"name": "sai", "job": "student"}
