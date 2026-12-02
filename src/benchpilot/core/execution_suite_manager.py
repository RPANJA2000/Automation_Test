
import json
import sqlite3

from datetime import datetime
from pathlib import Path
from uuid import uuid4


class ExecutionSuiteManager:

    def __init__(self):

        project_root = Path(__file__).resolve().parents[3]

        self.db_path = project_root / "data" / "benchpilot.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._create_table()

    def _connect(self):

        return sqlite3.connect(self.db_path)

    def _create_table(self):

        with self._connect() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS execution_suites (
                    suite_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    targets TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def create_suite(self, name, targets):

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Suite name cannot be empty")

        if not targets:
            raise ValueError("Suite must contain at least one target")

        suite = {
            "suite_id": str(uuid4()),
            "name": name.strip(),
            "targets": list(targets),
            "status": "PENDING",
            "created_at": datetime.now().isoformat()
        }

        with self._connect() as connection:

            connection.execute("""
                INSERT INTO execution_suites
                (suite_id, name, targets, status, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (
                suite["suite_id"],
                suite["name"],
                json.dumps(suite["targets"]),
                suite["status"],
                suite["created_at"]
            ))

        return suite

    def get_suites(self):

        with self._connect() as connection:

            rows = connection.execute("""
                SELECT suite_id, name, targets, status, created_at
                FROM execution_suites
                ORDER BY created_at DESC
            """).fetchall()

        return [
            {
                "suite_id": row[0],
                "name": row[1],
                "targets": json.loads(row[2]),
                "status": row[3],
                "created_at": row[4]
            }
            for row in rows
        ]

    def get_suite(self, suite_id):

        return next(
            (
                suite for suite in self.get_suites()
                if suite["suite_id"] == suite_id
            ),
            None
        )

    def add_targets(self, suite_id, targets):

        suite = self.get_suite(suite_id)

        if not suite:
            raise ValueError(f"Unknown suite: {suite_id}")

        suite["targets"].extend(targets)

        self._update_targets(suite_id, suite["targets"])

        return self.get_suite(suite_id)

    def remove_targets(self, suite_id, targets):

        suite = self.get_suite(suite_id)

        if not suite:
            raise ValueError(f"Unknown suite: {suite_id}")

        suite["targets"] = [
            target for target in suite["targets"]
            if target not in targets
        ]

        self._update_targets(suite_id, suite["targets"])

        return self.get_suite(suite_id)

    def _update_targets(self, suite_id, targets):

        with self._connect() as connection:

            connection.execute("""
                UPDATE execution_suites
                SET targets = ?
                WHERE suite_id = ?
            """, (json.dumps(targets), suite_id))

    def delete_suite(self, suite_id):

        with self._connect() as connection:

            cursor = connection.execute("""
                DELETE FROM execution_suites
                WHERE suite_id = ?
            """, (suite_id,))

        return cursor.rowcount > 0
