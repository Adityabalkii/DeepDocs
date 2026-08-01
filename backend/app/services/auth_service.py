import uuid
from datetime import datetime, timezone

import bcrypt

from app.core.database import get_db_connection


class AuthError(Exception):
    """Raised for authentication failures: duplicate email, invalid credentials, etc."""
    pass


class AuthService:
    """
    Handles user signup and login: password hashing/verification via
    bcrypt, and issuing simple opaque session tokens (not JWT) held in
    memory for the lifetime of the server process.
    """

    def __init__(self):
        # token -> user_id. In-memory by design: simple, and losing
        # sessions on server restart is an acceptable trade-off for a
        # student project — no persistent session table needed.
        self._tokens: dict[str, str] = {}

    def signup(self, email: str, password: str) -> str:
        password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

        with get_db_connection() as conn:
            existing = conn.execute(
                "SELECT id FROM users WHERE email = ?", (email,)
            ).fetchone()
            if existing:
                raise AuthError("An account with this email already exists.")

            user_id = str(uuid.uuid4())
            conn.execute(
                "INSERT INTO users (id, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
                (user_id, email, password_hash.decode("utf-8"), datetime.now(timezone.utc).isoformat()),
            )
            conn.commit()

        return self._issue_token(user_id)

    def login(self, email: str, password: str) -> str:
        with get_db_connection() as conn:
            row = conn.execute(
                "SELECT id, password_hash FROM users WHERE email = ?", (email,)
            ).fetchone()

        # Deliberately the same error message whether the email doesn't
        # exist or the password is wrong — never reveal which one was
        # incorrect, since that would let an attacker enumerate valid
        # email addresses.
        if row is None or not bcrypt.checkpw(
            password.encode("utf-8"), row["password_hash"].encode("utf-8")
        ):
            raise AuthError("Invalid email or password.")

        return self._issue_token(row["id"])

    def _issue_token(self, user_id: str) -> str:
        token = str(uuid.uuid4())
        self._tokens[token] = user_id
        return token

    def get_user_id_for_token(self, token: str) -> str | None:
        return self._tokens.get(token)