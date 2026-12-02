
import sqlite3
import uuid

from datetime import datetime, timezone
from pathlib import Path


class HistoryManager:

    def __init__(self, db_path=None):

        project_root = Path(__file__).resolve().parents[3]

        self.db_path = (
            Path(db_path)
            if db_path
            else project_root / "data" / "benchpilot.db"
        )

        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.initialize_database()

    def _connect(self):

        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    def initialize_database(self):
        with self._connect() as connection:
            connection.execute("""
                               CREATE TABLE IF NOT EXISTS executions
                               (
                                   execution_id
                                   TEXT
                                   PRIMARY
                                   KEY,
                                   start_time
                                   TEXT
                                   NOT
                                   NULL,
                                   end_time
                                   TEXT,
                                   total
                                   INTEGER
                                   DEFAULT
                                   0,
                                   passed
                                   INTEGER
                                   DEFAULT
                                   0,
                                   failed
                                   INTEGER
                                   DEFAULT
                                   0,
                                   skipped
                                   INTEGER
                                   DEFAULT
                                   0,
                                   exit_code
                                   INTEGER
                               )
                               """)

            # Migrate existing databases if necessary
            columns = [
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(executions)"
                ).fetchall()
            ]

            if "suite_name" not in columns:
                connection.execute("""
                                   ALTER TABLE executions
                                       ADD COLUMN suite_name TEXT NOT NULL
                                           DEFAULT 'Manual Execution'
                                   """)

            connection.execute("""
                               CREATE TABLE IF NOT EXISTS test_results
                               (
                                   result_id
                                   INTEGER
                                   PRIMARY
                                   KEY
                                   AUTOINCREMENT,
                                   execution_id
                                   TEXT
                                   NOT
                                   NULL,
                                   test_name
                                   TEXT
                                   NOT
                                   NULL,
                                   status
                                   TEXT
                                   NOT
                                   NULL,
                                   duration
                                   REAL
                                   DEFAULT
                                   0,
                                   details
                                   TEXT,
                                   FOREIGN
                                   KEY
                               (
                                   execution_id
                               )
                                   REFERENCES executions
                               (
                                   execution_id
                               )
                                   ON DELETE CASCADE
                                   )
                               """)

    def start_execution(self, suite_name="Manual Execution"):
        execution_id = str(uuid.uuid4())

        start_time = datetime.now(
            timezone.utc
        ).isoformat()

        with self._connect() as connection:
            connection.execute("""
                               INSERT INTO executions (execution_id,
                                                       suite_name,
                                                       start_time)
                               VALUES (?, ?, ?)
                               """, (
                                   execution_id,
                                   suite_name,
                                   start_time
                               ))

        return execution_id

    def add_test_result(self, execution_id, result):

        with self._connect() as connection:

            connection.execute("""
                INSERT INTO test_results (
                    execution_id,
                    test_name,
                    status,
                    duration,
                    details
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                execution_id,
                result["name"],
                result["status"],
                result.get("duration", 0),
                result.get("details", "")
            ))

    def complete_execution(self, execution_id, summary):

        end_time = datetime.now(
            timezone.utc
        ).isoformat()

        with self._connect() as connection:

            connection.execute("""
                UPDATE executions
                SET
                    end_time = ?,
                    total = ?,
                    passed = ?,
                    failed = ?,
                    skipped = ?,
                    exit_code = ?
                WHERE execution_id = ?
            """, (
                end_time,
                summary.get("total", 0),
                summary.get("passed", 0),
                summary.get("failed", 0),
                summary.get("skipped", 0),
                summary.get("exit_code"),
                execution_id
            ))

    def get_execution_history(self, limit=50):

        with self._connect() as connection:

            rows = connection.execute("""
                SELECT *
                FROM executions
                ORDER BY start_time DESC
                LIMIT ?
            """, (limit,)).fetchall()

            return [dict(row) for row in rows]

    def get_test_results(self, execution_id):

        with self._connect() as connection:

            rows = connection.execute("""
                SELECT *
                FROM test_results
                WHERE execution_id = ?
                ORDER BY result_id
            """, (execution_id,)).fetchall()

            return [dict(row) for row in rows]

    def get_overall_statistics(self):
        with self._connect() as connection:
            row = connection.execute("""
                                     SELECT COUNT(*)                  AS total_executions,
                                            COALESCE(SUM(total), 0)   AS total_tests,
                                            COALESCE(SUM(passed), 0)  AS passed,
                                            COALESCE(SUM(failed), 0)  AS failed,
                                            COALESCE(SUM(skipped), 0) AS skipped
                                     FROM executions
                                     """).fetchone()

            return dict(row)

    def delete_execution(self, execution_id):
        with self._connect() as connection:
            connection.execute("""
                               DELETE
                               FROM executions
                               WHERE execution_id = ?
                               """, (execution_id,))

    def delete_all_executions(self):
        with self._connect() as connection:
            connection.execute("""
                               DELETE
                               FROM executions
                               """)
