import sqlite3
from datetime import date
from utils.config import DB_PATH


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS news_ranking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            period TEXT NOT NULL,
            rank INTEGER NOT NULL,
            title TEXT NOT NULL,
            source TEXT,
            url TEXT,
            category TEXT,
            heat_score REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS stock_sector_ranking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            period TEXT NOT NULL,
            rank INTEGER NOT NULL,
            sector_name TEXT NOT NULL,
            net_inflow REAL,
            inflow REAL,
            outflow REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_news_date_period
            ON news_ranking(date, period);
        CREATE INDEX IF NOT EXISTS idx_stock_date_period
            ON stock_sector_ranking(date, period);
    """)
    conn.commit()
    conn.close()


def save_news_rankings(rankings: list[dict]):
    conn = get_conn()
    if rankings:
        d = rankings[0]["date"]
        p = rankings[0]["period"]
        conn.execute("DELETE FROM news_ranking WHERE date=? AND period=?", (d, p))
    conn.executemany(
        """INSERT INTO news_ranking (date, period, rank, title, source, url, category, heat_score)
           VALUES (:date, :period, :rank, :title, :source, :url, :category, :heat_score)""",
        rankings
    )
    conn.commit()
    conn.close()


def save_stock_rankings(rankings: list[dict]):
    conn = get_conn()
    if rankings:
        d = rankings[0]["date"]
        p = rankings[0]["period"]
        conn.execute("DELETE FROM stock_sector_ranking WHERE date=? AND period=?", (d, p))
    conn.executemany(
        """INSERT INTO stock_sector_ranking (date, period, rank, sector_name, net_inflow, inflow, outflow)
           VALUES (:date, :period, :rank, :sector_name, :net_inflow, :inflow, :outflow)""",
        rankings
    )
    conn.commit()
    conn.close()


def get_news_top(period: str, limit: int = 3) -> list[dict]:
    conn = get_conn()
    today = date.today().isoformat()
    rows = conn.execute(
        """SELECT * FROM news_ranking
           WHERE period=? AND date=?
           ORDER BY rank ASC LIMIT ?""",
        (period, today, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stock_top(period: str, limit: int = 3) -> list[dict]:
    conn = get_conn()
    today = date.today().isoformat()
    rows = conn.execute(
        """SELECT * FROM stock_sector_ranking
           WHERE period=? AND date=?
           ORDER BY rank ASC LIMIT ?""",
        (period, today, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_news_ranking_full(period: str) -> list[dict]:
    conn = get_conn()
    today = date.today().isoformat()
    rows = conn.execute(
        """SELECT * FROM news_ranking
           WHERE period=? AND date=?
           ORDER BY rank ASC""",
        (period, today)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stock_ranking_full(period: str) -> list[dict]:
    conn = get_conn()
    today = date.today().isoformat()
    rows = conn.execute(
        """SELECT * FROM stock_sector_ranking
           WHERE period=? AND date=?
           ORDER BY rank ASC""",
        (period, today)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_latest_update_time() -> str | None:
    conn = get_conn()
    row = conn.execute(
        "SELECT MAX(created_at) as t FROM news_ranking"
    ).fetchone()
    conn.close()
    return row["t"] if row and row["t"] else None
