import json
import sqlite3
from pathlib import Path
from typing import Any

from omni_lab.core.config import ROOT_DIR, get_settings


SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def get_connection() -> sqlite3.Connection:
    db_path = get_settings().resolved_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def insert_row(table: str, values: dict[str, Any]) -> int:
    allowed_tables = {
        "market_data",
        "derivative_metrics",
        "alerts",
        "news",
        "social_signals",
        "trade_ideas",
        "decision_journal",
        "omni_scores",
        "risk_checks",
    }
    if table not in allowed_tables:
        raise ValueError(f"Unsupported table: {table}")
    keys = list(values)
    placeholders = ", ".join("?" for _ in keys)
    columns = ", ".join(keys)
    payload = [json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v for v in values.values()]
    with get_connection() as conn:
        cursor = conn.execute(f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", payload)
        return int(cursor.lastrowid)


def fetch_recent(table: str, limit: int = 50) -> list[dict[str, Any]]:
    allowed_tables = {
        "market_data",
        "derivative_metrics",
        "alerts",
        "news",
        "social_signals",
        "trade_ideas",
        "decision_journal",
        "omni_scores",
        "risk_checks",
    }
    if table not in allowed_tables:
        raise ValueError(f"Unsupported table: {table}")
    with get_connection() as conn:
        rows = conn.execute(f"SELECT * FROM {table} ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(row) for row in rows]


def project_path(*parts: str) -> Path:
    return ROOT_DIR.joinpath(*parts)

