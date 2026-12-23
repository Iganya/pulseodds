import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


def get_json(url: str, params: dict | None = None):
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    session.mount("https://", HTTPAdapter(max_retries=retry))
    response = session.get(url, params=params, timeout=10)
    if not response.ok:
        # Do not log the full URL: it can contain your API key.
        raise RuntimeError(f"Request failed with status {response.status_code}")
    return response.json()