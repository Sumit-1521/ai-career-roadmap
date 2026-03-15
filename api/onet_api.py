import requests
from config.settings import ONET_API_KEY

BASE_URL = "https://api-v2.onetcenter.org"


def test_onet():
    url = f"{BASE_URL}/about/"
    headers = {
        "X-API-Key": "r2wBh-3mbRL-rVUOF-sd2Ro"
    }

    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()