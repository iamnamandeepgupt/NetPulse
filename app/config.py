import os

from dotenv import load_dotenv
from sqlalchemy import URL

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL") or URL.create(
    "mysql+pymysql",
    username=os.getenv("MYSQL_USER", "netpulse_user"),
    password=os.getenv("MYSQL_PASSWORD", "change_me"),
    host=os.getenv("MYSQL_HOST", "localhost"),
    port=int(os.getenv("MYSQL_PORT", "3306")),
    database=os.getenv("MYSQL_DB", "netpulse_db"),
)
STORAGE = os.getenv("NETPULSE_STORAGE", "memory").lower()