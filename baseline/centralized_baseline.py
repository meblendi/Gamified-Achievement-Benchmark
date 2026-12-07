import sqlite3
import time
from typing import Dict


class CentralizedAchievementStore:
    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_tables()

    def _init_tables(self) -> None:
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS user_points (
                    player TEXT PRIMARY KEY,
                    points INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS completed_challenges (
                    player TEXT NOT NULL,
                    challenge_id INTEGER NOT NULL,
                    points_awarded INTEGER NOT NULL,
                    metadata_uri TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    PRIMARY KEY (player, challenge_id)
                )
                """
            )

    def complete_challenge(
        self, player: str, challenge_id: int, points: int, metadata_uri: str
    ) -> Dict[str, float]:
        start = time.perf_counter()
        cur = self.conn.cursor()

        existing = cur.execute(
            "SELECT 1 FROM completed_challenges WHERE player = ? AND challenge_id = ?",
            (player, challenge_id),
        ).fetchone()

        if existing is not None:
            raise ValueError(f"Challenge {challenge_id} already completed for {player}")

        with self.conn:
            cur.execute(
                """
                INSERT INTO completed_challenges (player, challenge_id, points_awarded, metadata_uri, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (player, challenge_id, points, metadata_uri, time.time()),
            )
            cur.execute(
                """
                INSERT INTO user_points (player, points)
                VALUES (?, ?)
                ON CONFLICT(player) DO UPDATE SET points = points + excluded.points
                """,
                (player, points),
            )

        elapsed_ms = (time.perf_counter() - start) * 1000.0
        return {"latency_ms": elapsed_ms}

    def get_points(self, player: str) -> int:
        row = self.conn.execute(
            "SELECT points FROM user_points WHERE player = ?", (player,)
        ).fetchone()
        return int(row[0]) if row else 0

    def close(self) -> None:
        self.conn.close()