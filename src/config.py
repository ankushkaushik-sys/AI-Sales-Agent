
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

try:
    import streamlit as st
    SECRETS = st.secrets
except Exception:
    SECRETS = {}

def get_setting(key, default=""):
    return os.getenv(key) or SECRETS.get(key, default)

OPENAI_API_KEY = get_setting("OPENAI_API_KEY")
OPENAI_MODEL = get_setting("OPENAI_MODEL", "gpt-4o-mini")
EMBEDDING_MODEL = get_setting(
    "OPENAI_EMBEDDING_MODEL",
    "text-embedding-3-small"
)

DB_PATH = Path(
    get_setting("DATABASE_PATH", "data/sales_agent.db")
)

if not DB_PATH.is_absolute():
    DB_PATH = ROOT / DB_PATH

DB_PATH.parent.mkdir(parents=True, exist_ok=True)
