"""Безопасность: хеширование паролей (PBKDF2-HMAC-SHA256) и роли."""

import hashlib
import hmac
import secrets

from .models import User

# Параметры PBKDF2 подобраны в соответствии с рекомендациями NIST SP 800-132
_PBKDF2_ITERATIONS = 240_000


def hash_password(password: str) -> str:
    """Возвращает строку вида 'salt$hash'."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), _PBKDF2_ITERATIONS
    )
    return f"{salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Проверка пароля в постоянном времени (защита от timing-атак)."""
    try:
        salt, digest_hex = stored.split("$", 1)
    except ValueError:
        return False
    expected = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), _PBKDF2_ITERATIONS
    )
    return hmac.compare_digest(expected.hex(), digest_hex)


class AuthService:
    """Регистрация пользователей и контроль доступа по ролям."""

    ROLE_PERMISSIONS = {
        "client": {"deposit", "withdraw", "transfer", "view_balance"},
        "operator": {"view_balance", "view_audit"},
        "admin": {"deposit", "withdraw", "transfer", "view_balance",
                  "view_audit", "block_account"},
    }

    def __init__(self) -> None:
        self._users: dict[str, User] = {}

    def register(self, username: str, password: str, role: str = "client") -> User:
        if username in self._users:
            raise ValueError("Пользователь уже существует")
        if len(password) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов")
        user = User(username=username, password_hash=hash_password(password), role=role)
        self._users[username] = user
        return user

    def login(self, username: str, password: str) -> User:
        user = self._users.get(username)
        if user is None or not user.is_active:
            raise PermissionError("Неверный логин или пароль")
        if not verify_password(password, user.password_hash):
            raise PermissionError("Неверный логин или пароль")
        return user

    def authorize(self, user: User, action: str) -> None:
        if action not in self.ROLE_PERMISSIONS.get(user.role, set()):
            raise PermissionError(f"Роль '{user.role}' не имеет права '{action}'")
