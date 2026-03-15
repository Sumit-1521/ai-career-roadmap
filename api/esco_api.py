import requests

BASE_URL = "https://ec.europa.eu/esco/api"


def test_esco():
    url = f"{BASE_URL}/search"
    params = {
        "text": "data analyst",
        "type": "occupation"
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()