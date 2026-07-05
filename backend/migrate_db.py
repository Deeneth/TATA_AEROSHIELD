"""
migrate_db.py — Run this ONCE to migrate digital_twin.db schema.
Stop main.py and the Streamlit dashboard before running.

Usage:
    python migrate_db.py
"""
import sqlite3
import os
import sys

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "digital_twin.db")

def get_columns(cur, table):
    cur.execute(f"PRAGMA table_info({table})")
    return [r[1] for r in cur.fetchall()]

def migrate():
    if not os.path.exists(DB_PATH):
        print(f"[INFO] No database found at {DB_PATH}. Nothing to migrate.")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    cur = conn.cursor()

    # ── engine_history ────────────────────────────────────────────────────────
    cols = get_columns(cur, "engine_history")
    print(f"[INFO] engine_history columns: {cols}")

    if "id" not in cols:
        print("[MIGRATE] engine_history: adding id AUTOINCREMENT PK ...")
        cur.execute("ALTER TABLE engine_history RENAME TO _engine_history_old")
        cur.execute("""
            CREATE TABLE engine_history (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp     TEXT    NOT NULL,
                rpm           REAL,
                temperature   REAL,
                pressure      REAL,
                fuel          REAL,
                oil           REAL,
                vibration     REAL,
                health        REAL,
                running_hours REAL,
                prediction    TEXT
            )
        """)
        cur.execute("""
            INSERT INTO engine_history
                (timestamp, rpm, temperature, pressure, fuel, oil,
                 vibration, health, running_hours, prediction)
            SELECT timestamp, rpm, temperature, pressure, fuel, oil,
                   vibration, health, running_hours, prediction
            FROM _engine_history_old
            ORDER BY timestamp ASC
        """)
        cur.execute("DROP TABLE _engine_history_old")
        conn.commit()
        print("[MIGRATE] engine_history migration complete.")
    else:
        print("[OK] engine_history already has id column.")

    # ── engine_events ─────────────────────────────────────────────────────────
    cols_ev = get_columns(cur, "engine_events")
    print(f"[INFO] engine_events columns: {cols_ev}")
    if "id" not in cols_ev:
        print("[MIGRATE] engine_events: adding id AUTOINCREMENT PK ...")
        cur.execute("ALTER TABLE engine_events RENAME TO _engine_events_old")
        cur.execute("""
            CREATE TABLE engine_events (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp   TEXT,
                event_type  TEXT,
                severity    TEXT,
                description TEXT
            )
        """)
        cur.execute("""
            INSERT INTO engine_events (timestamp, event_type, severity, description)
            SELECT timestamp, event_type, severity, description
            FROM _engine_events_old
        """)
        cur.execute("DROP TABLE _engine_events_old")
        conn.commit()
        print("[MIGRATE] engine_events migration complete.")
    else:
        print("[OK] engine_events already has id column.")

    # ── Final verification ────────────────────────────────────────────────────
    cur.execute("PRAGMA table_info(engine_history)")
    final_cols = [r[1] for r in cur.fetchall()]
    cur.execute("SELECT COUNT(*) FROM engine_history")
    row_count = cur.fetchone()[0]
    cur.execute("SELECT id, timestamp FROM engine_history ORDER BY id DESC LIMIT 3")
    samples = cur.fetchall()

    conn.close()

    print(f"\n[VERIFY] engine_history columns : {final_cols}")
    print(f"[VERIFY] Total rows preserved   : {row_count}")
    print(f"[VERIFY] Latest 3 rows          : {samples}")
    print("\n[DONE] Migration successful. You can now restart main.py and the dashboard.")

if __name__ == "__main__":
    migrate()
