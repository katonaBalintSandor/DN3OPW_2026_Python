import sys
from pathlib import Path
import os
import pytest
from dotenv import load_dotenv
import mysql.connector
import bcrypt
import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

@pytest.fixture(scope="session")
def php_api_base_url():
    return os.getenv("PHP_API_BASE_URL", "http://127.0.0.1/szakdolgozat_api")


@pytest.fixture
def http():
    return requests.Session()


@pytest.fixture(scope="session", autouse=True)
def load_test_env():
    env_path = PROJECT_ROOT / ".env.test"
    load_dotenv(env_path, override=True)


@pytest.fixture(scope="session")
def db_connection():
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "libraries_test"),
        autocommit=False,
    )
    yield conn
    conn.close()


@pytest.fixture
def clean_tables(db_connection):
    cursor = db_connection.cursor()
    try:
        cursor.execute("SET FOREIGN_KEY_CHECKS=0")
        for table in [
            "comments",
            "topics",
            "on_lease",
            "library_stock",
            "events",
            "books",
            "admins",
            "users",
            "library",
        ]:
            try:
                cursor.execute(f"TRUNCATE TABLE {table}")
            except Exception:
                pass
        cursor.execute("SET FOREIGN_KEY_CHECKS=1")
        db_connection.commit()
        yield
    finally:
        cursor.close()


@pytest.fixture
def hashed_password():
    return bcrypt.hashpw("titok123".encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


@pytest.fixture
def seeded_library(db_connection, clean_tables):
    cursor = db_connection.cursor()
    cursor.execute("""
        INSERT INTO library (name, city, picture)
        VALUES (%s, %s, %s)
    """, ("Teszt Könyvtár", "Budapest", "library.png"))
    db_connection.commit()
    library_id = cursor.lastrowid
    cursor.close()
    return library_id


@pytest.fixture
def seeded_user(db_connection, clean_tables, hashed_password):
    cursor = db_connection.cursor()
    cursor.execute("""
        INSERT INTO users (lastname, firstname, username, email, password)
        VALUES (%s, %s, %s, %s, %s)
    """, ("Teszt", "Elek", "tesztuser", "teszt@example.com", hashed_password))
    db_connection.commit()
    user_id = cursor.lastrowid
    cursor.close()
    return user_id