"""SQLite persistence, indexing, and query helpers for Order Desk."""

import csv
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path

from order_desk.templates import build_suggested_reply

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DB_PATH = DATA_DIR / "order_desk.db"


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db(force_reload: bool = False) -> None:
    """Create tables and B-tree indexes, and seed from CSVs if empty or force_reload."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                customer_phone TEXT NOT NULL,
                customer_name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL,
                courier TEXT,
                awb TEXT,
                pincode TEXT,
                items TEXT,
                total REAL
            );

            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                customer_phone TEXT NOT NULL,
                created_at TEXT NOT NULL,
                channel TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL,
                reply_text TEXT,
                replied_at TEXT
            );

            CREATE INDEX IF NOT EXISTS idx_orders_phone_created
                ON orders (customer_phone, created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_orders_awb
                ON orders (awb);
            CREATE INDEX IF NOT EXISTS idx_tickets_phone_status
                ON tickets (customer_phone, status);
            CREATE INDEX IF NOT EXISTS idx_tickets_status_created
                ON tickets (status, created_at DESC);
            """
        )

        count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        if count == 0 or force_reload:
            conn.execute("DELETE FROM orders")
            conn.execute("DELETE FROM tickets")

            with open(DATA_DIR / "orders.csv", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
                conn.executemany(
                    """
                    INSERT INTO orders (order_id, customer_phone, customer_name, created_at, status, courier, awb, pincode, items, total)
                    VALUES (:order_id, :customer_phone, :customer_name, :created_at, :status, :courier, :awb, :pincode, :items, :total)
                    """,
                    rows,
                )

            with open(DATA_DIR / "tickets.csv", encoding="utf-8") as f:
                t_rows = list(csv.DictReader(f))
                conn.executemany(
                    """
                    INSERT INTO tickets (ticket_id, customer_phone, created_at, channel, message, status)
                    VALUES (:ticket_id, :customer_phone, :created_at, :channel, :message, :status)
                    """,
                    t_rows,
                )
            conn.commit()


def _is_delayed(order: dict, now: datetime | None = None) -> bool:
    if order["status"] != "shipped":
        return False
    ref = now or datetime.now()
    created = datetime.fromisoformat(order["created_at"])
    return (ref - created) > timedelta(days=7)


def _open_ticket_counts(conn: sqlite3.Connection) -> dict[str, int]:
    rows = conn.execute(
        "SELECT customer_phone, COUNT(*) AS cnt FROM tickets WHERE status = 'open' GROUP BY customer_phone"
    ).fetchall()
    return {r["customer_phone"]: r["cnt"] for r in rows}


def search_orders(query: str) -> dict:
    """Search by phone number, order ID, or AWB; return all orders for matched customer(s), newest first."""
    q = query.strip()
    if not q:
        return {"query": q, "orders": [], "matched_phones": []}

    with get_connection() as conn:
        # Find distinct customer_phone(s) matching order_id, customer_phone, or awb
        phone_rows = conn.execute(
            """
            SELECT DISTINCT customer_phone
            FROM orders
            WHERE LOWER(order_id) = LOWER(?)
               OR customer_phone = ?
               OR LOWER(awb) = LOWER(?)
            """,
            (q, q, q),
        ).fetchall()

        # Fallback partial match if exact match found nothing
        if not phone_rows:
            like_q = f"%{q}%"
            phone_rows = conn.execute(
                """
                SELECT DISTINCT customer_phone
                FROM orders
                WHERE order_id LIKE ?
                   OR customer_phone LIKE ?
                   OR awb LIKE ?
                LIMIT 10
                """,
                (like_q, like_q, like_q),
            ).fetchall()

        phones = [r["customer_phone"] for r in phone_rows]
        if not phones:
            return {"query": q, "orders": [], "matched_phones": []}

        placeholders = ",".join("?" for _ in phones)
        order_rows = conn.execute(
            f"""
            SELECT * FROM orders
            WHERE customer_phone IN ({placeholders})
            ORDER BY created_at DESC
            """,
            phones,
        ).fetchall()

        open_counts = _open_ticket_counts(conn)
        now = datetime.now()
        orders = []
        for r in order_rows:
            d = dict(r)
            d["is_delayed"] = _is_delayed(d, now)
            d["open_ticket_count"] = open_counts.get(d["customer_phone"], 0)
            d["multi_open_tickets"] = d["open_ticket_count"] > 1
            orders.append(d)

        return {"query": q, "orders": orders, "matched_phones": phones}


def list_open_tickets() -> list[dict]:
    """Return all open tickets with each customer's latest order, flags, and suggested reply."""
    with get_connection() as conn:
        t_rows = conn.execute(
            "SELECT * FROM tickets WHERE status = 'open' ORDER BY created_at DESC"
        ).fetchall()
        open_counts = _open_ticket_counts(conn)
        now = datetime.now()

        enriched = []
        for t in t_rows:
            td = dict(t)
            latest_row = conn.execute(
                """
                SELECT * FROM orders
                WHERE customer_phone = ?
                ORDER BY created_at DESC
                LIMIT 1
                """,
                (td["customer_phone"],),
            ).fetchone()

            latest_order = None
            if latest_row:
                latest_order = dict(latest_row)
                latest_order["is_delayed"] = _is_delayed(latest_order, now)

            cnt = open_counts.get(td["customer_phone"], 0)
            td["open_ticket_count"] = cnt
            td["multi_open_tickets"] = cnt > 1
            td["latest_order"] = latest_order
            td["suggested_reply"] = build_suggested_reply(latest_order)
            enriched.append(td)

        return enriched


def send_ticket_reply(ticket_id: str, reply_text: str) -> dict | None:
    """Save support's edited reply and mark the ticket as resolved."""
    now_iso = datetime.now().isoformat(timespec="seconds")
    with get_connection() as conn:
        cur = conn.execute(
            """
            UPDATE tickets
            SET status = 'closed', reply_text = ?, replied_at = ?
            WHERE ticket_id = ?
            """,
            (reply_text.strip(), now_iso, ticket_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            return None
        row = conn.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
        return dict(row) if row else None


def get_stats() -> dict:
    """Summary metrics for the Order Desk header."""
    with get_connection() as conn:
        total_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        open_tickets = conn.execute("SELECT COUNT(*) FROM tickets WHERE status = 'open'").fetchone()[0]
        shipped_rows = conn.execute("SELECT created_at, status FROM orders WHERE status = 'shipped'").fetchall()
        now = datetime.now()
        delayed_orders = sum(1 for r in shipped_rows if _is_delayed(dict(r), now))
        multi_ticket_customers = conn.execute(
            "SELECT COUNT(*) FROM (SELECT customer_phone FROM tickets WHERE status = 'open' GROUP BY customer_phone HAVING COUNT(*) > 1)"
        ).fetchone()[0]
        return {
            "total_orders": total_orders,
            "open_tickets": open_tickets,
            "delayed_orders": delayed_orders,
            "multi_ticket_customers": multi_ticket_customers,
        }
