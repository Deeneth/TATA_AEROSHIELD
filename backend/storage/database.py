import sqlite3
from datetime import datetime, timezone

import pandas as pd

from config import DB_FILE, DEFAULT_RUNTIME_STATE, TELEMETRY_COLUMNS


class Database:
    def __init__(self, db_path: str = DB_FILE):
        self.db_path = db_path
        self._initialize_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        return conn

    def _initialize_db(self):
        AI_COLUMNS = [
            "health_score",
            "predicted_rul",
            "reconstruction_error",
            "risk_level",
            "anomaly",
            "activate_digital_twin",
        ]
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='engine_history'")
            table_exists = cur.fetchone() is not None

            recreate = False
            if table_exists:
                cur.execute("PRAGMA table_info(engine_history)")
                cols = [row[1] for row in cur.fetchall()]
                expected = {"id", "timestamp", "running_hours", *TELEMETRY_COLUMNS, *AI_COLUMNS}
                if set(cols) != expected:
                    recreate = True

            if recreate:
                conn.execute("DROP TABLE IF EXISTS engine_history")
                conn.execute("DROP TABLE IF EXISTS engine_events")

            # Check simulation_runtime table schema consistency
            cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='simulation_runtime'")
            runtime_exists = cur.fetchone() is not None
            if runtime_exists:
                cur.execute("PRAGMA table_info(simulation_runtime)")
                r_cols = [row[1] for row in cur.fetchall()]
                expected_runtime = {
                    "id",
                    "running",
                    "source_type",
                    "simulation_speed",
                    "wear_multiplier",
                    "dataset_position",
                    "scenario_profile",
                    "throttle",
                }
                if set(r_cols) != expected_runtime:
                    conn.execute("DROP TABLE IF EXISTS simulation_runtime")

            telemetry_columns_sql = ",\n                    ".join(
                f"{column} {'INTEGER' if column in {'unit', 'cycle'} else 'REAL'}"
                for column in TELEMETRY_COLUMNS
            )
            ai_columns_sql = ",\n                    ".join(
                f"{column} {'INTEGER' if column in {'anomaly', 'activate_digital_twin'} else 'TEXT' if column == 'risk_level' else 'REAL'}"
                for column in AI_COLUMNS
            )
            conn.execute(
                f"""
                CREATE TABLE IF NOT EXISTS engine_history (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp     TEXT NOT NULL,
                    {telemetry_columns_sql},
                    running_hours REAL,
                    {ai_columns_sql}
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS engine_events (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp   TEXT,
                    event_type  TEXT,
                    severity    TEXT,
                    description TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS simulation_runtime (
                    id                INTEGER PRIMARY KEY CHECK (id = 1),
                    running           INTEGER,
                    source_type       TEXT,
                    simulation_speed  REAL,
                    wear_multiplier   REAL,
                    dataset_position  INTEGER,
                    scenario_profile  TEXT,
                    throttle          REAL
                )
                """
            )
            conn.execute(
                """
                INSERT OR IGNORE INTO simulation_runtime (
                    id, running, source_type, simulation_speed, wear_multiplier,
                    dataset_position, scenario_profile, throttle
                )
                VALUES (1, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    DEFAULT_RUNTIME_STATE["running"],
                    DEFAULT_RUNTIME_STATE["source_type"],
                    DEFAULT_RUNTIME_STATE["simulation_speed"],
                    DEFAULT_RUNTIME_STATE["wear_multiplier"],
                    DEFAULT_RUNTIME_STATE["dataset_position"],
                    DEFAULT_RUNTIME_STATE["scenario_profile"],
                    DEFAULT_RUNTIME_STATE["throttle"],
                ),
            )
            conn.commit()

    def log_telemetry(self, state: dict):
        AI_COLUMNS = [
            "health_score",
            "predicted_rul",
            "reconstruction_error",
            "risk_level",
            "anomaly",
            "activate_digital_twin",
        ]
        insert_columns = ["timestamp", *TELEMETRY_COLUMNS, "running_hours", *AI_COLUMNS]
        placeholders = ", ".join("?" for _ in insert_columns)
        values = [state.get(column) for column in insert_columns]
        with self._get_connection() as conn:
            conn.execute(
                f"""
                INSERT INTO engine_history ({", ".join(insert_columns)})
                VALUES ({placeholders})
                """,
                values,
            )
            conn.commit()

    def log_event(self, event_type: str, severity: str, description: str):
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO engine_events (timestamp, event_type, severity, description)
                VALUES (?, ?, ?, ?)
                """,
                (timestamp, event_type, severity, description),
            )
            conn.commit()

    def get_history(self, limit: int = 60) -> pd.DataFrame:
        with self._get_connection() as conn:
            df = pd.read_sql_query(
                "SELECT * FROM engine_history ORDER BY id DESC LIMIT ?",
                conn,
                params=(limit,),
            )
        if not df.empty:
            df = df.iloc[::-1].reset_index(drop=True)
        return df

    def get_events(self, limit: int = 50) -> pd.DataFrame:
        with self._get_connection() as conn:
            return pd.read_sql_query(
                "SELECT * FROM engine_events ORDER BY id DESC LIMIT ?",
                conn,
                params=(limit,),
            )

    def get_latest_state(self) -> dict:
        with self._get_connection() as conn:
            cur = conn.execute("SELECT * FROM engine_history ORDER BY id DESC LIMIT 1")
            row = cur.fetchone()
            if row is None:
                return {}
            columns = [desc[0] for desc in cur.description]
            return dict(zip(columns, row))

    def get_runtime_state(self) -> dict:
        with self._get_connection() as conn:
            cur = conn.execute("SELECT * FROM simulation_runtime WHERE id = 1")
            row = cur.fetchone()
            columns = [desc[0] for desc in cur.description]
            runtime = dict(zip(columns, row))
        runtime.pop("id", None)
        return runtime

    def update_runtime_state(self, **kwargs):
        if not kwargs:
            return
        allowed = {
            "running",
            "source_type",
            "simulation_speed",
            "wear_multiplier",
            "dataset_position",
            "scenario_profile",
            "throttle",
        }
        filtered = {key: value for key, value in kwargs.items() if key in allowed}
        if not filtered:
            return
        assignments = ", ".join(f"{key} = ?" for key in filtered)
        with self._get_connection() as conn:
            conn.execute(
                f"UPDATE simulation_runtime SET {assignments} WHERE id = 1",
                tuple(filtered.values()),
            )
            conn.commit()

    def clear_data(self):
        with self._get_connection() as conn:
            conn.execute("DELETE FROM engine_history")
            conn.execute("DELETE FROM engine_events")
            conn.execute("DELETE FROM sqlite_sequence WHERE name IN ('engine_history','engine_events')")
            conn.execute(
                """
                UPDATE simulation_runtime
                SET running = ?, source_type = ?, simulation_speed = ?, wear_multiplier = ?,
                    dataset_position = ?, scenario_profile = ?, throttle = ?
                WHERE id = 1
                """,
                (
                    DEFAULT_RUNTIME_STATE["running"],
                    DEFAULT_RUNTIME_STATE["source_type"],
                    DEFAULT_RUNTIME_STATE["simulation_speed"],
                    DEFAULT_RUNTIME_STATE["wear_multiplier"],
                    DEFAULT_RUNTIME_STATE["dataset_position"],
                    DEFAULT_RUNTIME_STATE["scenario_profile"],
                    DEFAULT_RUNTIME_STATE["throttle"],
                ),
            )
            conn.commit()
