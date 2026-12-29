import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

VM_HOST = "192.168.252.3"
VM_PORT = 8443
VM_URL = f"https://{VM_HOST}:{VM_PORT}"

# Paths
DATA_DIR = ROOT / "data"
LANDING_DIR = ROOT / "landing"
CERT_DIR = Path.home() / "certs"
CERT_FILE = CERT_DIR / "cert.pem"
CA_FILE = Path.home() / "Library/Application Support/mkcert/rootCA.pem"

KEY_FILE = CERT_DIR / "key.pem"
SEED_FILE = DATA_DIR / "seed.csv"
POOL_FILE = DATA_DIR / "pool.csv"
OUTBOX_DIR = ROOT / "outbox"
LANDING_INDEX = LANDING_DIR / "index.jsonl"

# Decisions from the design doc
LABEL_DELAY_DAYS = 3
NO_BATCH_ALERT_HOURS = 3
SEED_SIZE = 200
RANDOM_STATE = 42

# Secrets: None if missing from .env, so failures show up where they're used
PENGUIN_API_KEY = os.getenv("PENGUIN_API_KEY")