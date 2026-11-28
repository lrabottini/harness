import os

DB_URL = os.getenv("PEDIDOS_DB_URL")
TIMEOUT_MS = int(os.getenv("PEDIDOS_TIMEOUT_MS", "5000"))
