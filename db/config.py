"""
db/config.py — Paramètres de connexion PostgreSQL
Modifiez DB_CONFIG selon votre installation.
"""
import psycopg2
from psycopg2 import OperationalError

DB_CONFIG = {
    "host":     "localhost",
    "port":     5432,
    "dbname":   "banques_dbs",
    "user":     "postgres",
    "password": "123456",
}


def get_connection():
    try:
        return psycopg2.connect(**DB_CONFIG)
    except OperationalError as e:
        raise ConnectionError(
            f"Connexion PostgreSQL impossible.\n"
            f"Verifiez que le serveur est demarre et que db/config.py est correct.\n\n"
            f"Detail : {e}"
        )


def test_connection() -> bool:
    try:
        get_connection().close()
        return True
    except ConnectionError:
        return False
