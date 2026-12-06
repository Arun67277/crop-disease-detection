"""Lightweight SQLite + PBKDF2 user authentication and session management for AgroSense."""

from __future__ import annotations

from contextlib import contextmanager
import hashlib
import hmac
import secrets
import sqlite3
import time
from pathlib import Path
from typing import Dict, Iterator, Optional

SESSION_TTL_SECONDS = 7 * 24 * 3600  # 7 days


class AuthStore:
    """Manages farmer/user accounts and session tokens in SQLite."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()
        self._ensure_demo_user()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    farm_location TEXT NOT NULL DEFAULT '',
                    password_hash TEXT NOT NULL,
                    created_at INTEGER NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    token TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    expires_at INTEGER NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
                )
                """
            )

    @staticmethod
    def _hash_password(password: str, salt: Optional[str] = None) -> str:
        salt_hex = salt or secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt_hex.encode("utf-8"),
            120_000,
        ).hex()
        return f"{salt_hex}${digest}"

    @classmethod
    def _verify_password(cls, password: str, stored_hash: str) -> bool:
        try:
            salt_hex, expected_digest = stored_hash.split("$", 1)
        except ValueError:
            return False
        candidate = cls._hash_password(password, salt=salt_hex).split("$", 1)[1]
        return hmac.compare_digest(candidate, expected_digest)

    def _ensure_demo_user(self) -> None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id FROM users WHERE email = ?", ("farmer@agrosense.in",)
            ).fetchone()
            if row is None:
                conn.execute(
                    """
                    INSERT INTO users (full_name, email, farm_location, password_hash, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        "Demo Farmer",
                        "farmer@agrosense.in",
                        "Bhopal, Madhya Pradesh",
                        self._hash_password("agrosense123"),
                        int(time.time()),
                    ),
                )

    def register_user(
        self,
        full_name: str,
        email: str,
        password: str,
        farm_location: str = "",
    ) -> Dict:
        """Create a new user account and return its public profile."""
        clean_name = full_name.strip()
        clean_email = email.strip().lower()
        clean_loc = farm_location.strip()
        if len(clean_name) < 2:
            raise ValueError("Please enter your full name (at least 2 characters).")
        if "@" not in clean_email or "." not in clean_email.split("@")[-1]:
            raise ValueError("Please enter a valid email address.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters long.")

        pw_hash = self._hash_password(password)
        now = int(time.time())
        try:
            with self._connect() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO users (full_name, email, farm_location, password_hash, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (clean_name, clean_email, clean_loc, pw_hash, now),
                )
                user_id = cur.lastrowid
        except sqlite3.IntegrityError as exc:
            raise ValueError("An account with this email already exists.") from exc

        return {
            "id": user_id,
            "full_name": clean_name,
            "email": clean_email,
            "farm_location": clean_loc,
        }

    def login_user(self, email: str, password: str) -> Dict:
        """Verify credentials and issue a new session token."""
        clean_email = email.strip().lower()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, full_name, email, farm_location, password_hash FROM users WHERE email = ?",
                (clean_email,),
            ).fetchone()
            if row is None or not self._verify_password(password, row["password_hash"]):
                raise ValueError("Invalid email or password.")

            token = secrets.token_urlsafe(32)
            expires_at = int(time.time()) + SESSION_TTL_SECONDS
            conn.execute(
                "INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)",
                (token, row["id"], expires_at),
            )
            return {
                "token": token,
                "user": {
                    "id": row["id"],
                    "full_name": row["full_name"],
                    "email": row["email"],
                    "farm_location": row["farm_location"],
                },
            }

    def get_user_by_token(self, token: str) -> Optional[Dict]:
        """Return user profile for a valid, non-expired session token."""
        if not token:
            return None
        now = int(time.time())
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT u.id, u.full_name, u.email, u.farm_location, s.expires_at
                FROM sessions s
                JOIN users u ON u.id = s.user_id
                WHERE s.token = ?
                """,
                (token,),
            ).fetchone()
            if row is None:
                return None
            if int(row["expires_at"]) < now:
                conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
                return None
            return {
                "id": row["id"],
                "full_name": row["full_name"],
                "email": row["email"],
                "farm_location": row["farm_location"],
            }

    def logout_token(self, token: str) -> None:
        """Revoke an existing session token."""
        if not token:
            return
        with self._connect() as conn:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
