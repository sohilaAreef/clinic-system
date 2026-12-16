import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "clinic_db")
DB_USER = os.getenv("DB_USER", "clinic_app")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

PAGE_SIZE = 25
LOG_DIR = BASE_DIR / "logs"