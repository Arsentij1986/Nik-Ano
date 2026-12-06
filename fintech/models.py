"""Доменные модели приложения."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
import uuid


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class TxType(str, Enum):
    DEPOSIT = "deposit"
    WITHDRAW = "withdraw"
    TRANSFER = "transfer"
    FEE = "fee"


class TxStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    REJECTED = "rejected"


@dataclass
class Transaction:
    """Запись о финансовой операции."""
    tx_type: TxType
    amount: Decimal
    source: str | None
    target: str | None
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    status: TxStatus = TxStatus.PENDING
    description: str = ""
    created_at: datetime = field(default_factory=utcnow)
    completed_at: datetime | None = None

    def complete(self) -> None:
        self.status = TxStatus.COMPLETED
        self.completed_at = utcnow()

    def reject(self, reason: str) -> None:
        self.status = TxStatus.REJECTED
        self.description = reason


@dataclass
class Account:
    """Банковский счёт клиента."""
    owner_id: str
    currency: str = "RUB"
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    balance: Decimal = Decimal("0.00")
    opened_at: datetime = field(default_factory=utcnow)
    is_blocked: bool = False
    daily_limit: Decimal = Decimal("150000.00")  # лимит ЦБ РФ для дистанционных операций (демо)

    def can_spend(self, amount: Decimal) -> bool:
        return not self.is_blocked and self.balance >= amount


@dataclass
class User:
    """Пользователь системы."""
    username: str
    password_hash: str
    role: str = "client"          # client / operator / admin
    id: str = field(default_factory=lambda: uuid.uuid4().hex)
    is_active: bool = True
