
import sqlite3
import pandas as pd

from pathlib import Path
from contextlib import closing

BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = (
    BASE_DIR / "storage" / "user_history.db"
)

DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def init_db(db_path=DB_PATH):

    with closing(sqlite3.connect(db_path)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                state TEXT NOT NULL,
                location TEXT NOT NULL,
                area_type TEXT NOT NULL,
                sqft REAL NOT NULL,
                bhk INTEGER NOT NULL,
                bath INTEGER NOT NULL,
                balcony INTEGER NOT NULL,
                predicted_price REAL NOT NULL
            )
        """)

        conn.commit()


def save_prediction(
    state,
    location,
    area_type,
    sqft,
    bhk,
    bath,
    balcony,
    predicted_price,
    *,
    user_id,
    db_path=DB_PATH
):

    with closing(sqlite3.connect(db_path)) as conn:

        conn.execute("""
            INSERT INTO predictions (
                user_id, state, location,
                area_type, sqft, bhk,
                bath, balcony, predicted_price
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            state,
            location,
            area_type,
            sqft,
            bhk,
            bath,
            balcony,
            predicted_price
        ))

        conn.commit()


def read_history(user_id, db_path=DB_PATH):

    with closing(sqlite3.connect(db_path)) as conn:

        return pd.read_sql_query(
            """
            SELECT * FROM predictions
            WHERE user_id = ?
            ORDER BY id DESC
            """,
            conn,
            params=(user_id,)
        )
