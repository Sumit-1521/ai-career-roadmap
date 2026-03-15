import requests
from config.settings import ADZUNA_APP_ID, ADZUNA_APP_KEY, DEFAULT_COUNTRY

BASE_URL = "https://api.adzuna.com/v1/api/jobs"


def test_adzuna():
    url = f"{BASE_URL}/{DEFAULT_COUNTRY}/search/1"
    params = {
        "app_id": "292e9604",
        "app_key": "89950d317d9460000447c9d84a3bcb61",
        "what": "analyst",
        "results_per_page": 3
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()

def search_jobs(query: str, page: int = 1, results_per_page: int = 5):
    url = f"{BASE_URL}/{DEFAULT_COUNTRY}/search/{page}"
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "what": query,
        "results_per_page": results_per_page
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()