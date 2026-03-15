import os
from dotenv import load_dotenv

load_dotenv()

ONET_API_KEY = os.getenv("ONET_API_KEY")

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY")

DEFAULT_COUNTRY = os.getenv("DEFAULT_COUNTRY", "in")
CACHE_TTL_HOURS = int(os.getenv("CACHE_TTL_HOURS", "24"))

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")
CACHE_DIR = os.path.join(BASE_DIR, "cache")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")