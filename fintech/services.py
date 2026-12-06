"""Бизнес-логика: счета, переводы, аудит операций."""

from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime

from .models import Account, Transaction, TxType, User
from .security import AuthService

TWO_PLACES = Decimal("0.01")


class AccountService:
    """Управление счетами и транзакциями.

    Инвариант системы: сумма балансов всех счетов не меняется
    при переводе между счетами (нет «создания денег»).
    """

    TRANSFER_FEE = Decimal("0.005")  # 0,5% комиссии за перевод

    def __init__(self, auth: AuthService) -> None:
        self.auth = auth
        self._accounts: dict[str, Account] = {}
        self._transactions: list[Transaction] = []

    # Создание счетов

    def open_account(self, user: User, currency: str = "RUB") -> Account:
        """Открытие счёта для аутентифицированного пользователя."""
        account = Account(owner_id=user.id, currency=currency.upper())
        self._accounts[account.id] = account
        return account

    def get_account(self, account_id: str) -> Account:
        account = self._accounts.get(account_id)
        if account is None:
            raise KeyError(f"Счёт {account_id} не найден")
        return account

    def balance(self, user: User, account_id: str) -> Decimal:
        self.auth.authorize(user, "view_balance")
        account = self.get_account(account_id)
        if account.owner_id != user.id and user.role != "admin":
            raise PermissionError("Доступ к чужому счёту запрещён")
        return account.balance

    # Базовые операции

    def deposit(self, user: User, account_id: str, amount: Decimal) -> Transaction:
        """Пополнение счёта."""
        self.auth.authorize(user, "deposit")
        amount = self._normalize(amount)
        account = self.get_account(account_id)
        tx = Transaction(tx_type=TxType.DEPOSIT, amount=amount, source=None, target=account_id)

        if account.is_blocked:
            tx.reject("Счёт заблокирован")
            self._transactions.append(tx)
            raise ValueError(tx.description)

        account.balance += amount
        tx.complete()
        self._transactions.append(tx)
        return tx

    def withdraw(self, user: User, account_id: str, amount: Decimal) -> Transaction:
        """Списание средств с проверкой лимита на день."""
        self.auth.authorize(user, "withdraw")
        amount = self._normalize(amount)
        account = self.get_account(account_id)
        tx = Transaction(tx_type=TxType.WITHDRAW, amount=amount, source=account_id, target=None)

        error = self._validate_withdraw(account, amount)
        if error:
            tx.reject(error)
            self._transactions.append(tx)
            raise ValueError(error)

        account.balance -= amount
        tx.complete()
        self._transactions.append(tx)
        return tx

    def transfer(self, user: User, source_id: str, target_id: str,
                 amount: Decimal) -> Transaction:
        """Перевод между счетами одной валюты с комиссией 0,5%."""
        self.auth.authorize(user, "transfer")
        amount = self._normalize(amount)
        source = self.get_account(source_id)
        target = self.get_account(target_id)
        fee = (amount * self.TRANSFER_FEE).quantize(TWO_PLACES, ROUND_HALF_UP)
        tx = Transaction(tx_type=TxType.TRANSFER, amount=amount,
                         source=source_id, target=target_id,
                         description=f"Комиссия {fee} {source.currency}")

        if source.currency != target.currency:
            tx.reject("Валюты счетов не совпадают")
            self._transactions.append(tx)
            raise ValueError(tx.description)

        error = self._validate_withdraw(source, amount + fee)
        if error:
            tx.reject(error)
            self._transactions.append(tx)
            raise ValueError(error)

        source.balance -= amount + fee
        target.balance += amount
        fee_tx = Transaction(tx_type=TxType.FEE, amount=fee,
                             source=source_id, target=None)
        tx.complete()
        fee_tx.complete()
        self._transactions.extend([tx, fee_tx])
        return tx

    # Аудит

    def audit_log(self, user: User) -> list[dict]:
        """Журнал операций — доступен операторам и администраторам."""
        self.auth.authorize(user, "view_audit")
        return [
            {
                "id": t.id,
                "type": t.tx_type.value,
                "amount": str(t.amount),
                "source": t.source,
                "target": t.target,
                "status": t.status.value,
                "created_at": t.created_at.isoformat(),
                "description": t.description,
            }
            for t in self._transactions
        ]

    # Внутренние методы

    @staticmethod
    def _normalize(amount: Decimal) -> Decimal:
        amount = Decimal(amount).quantize(TWO_PLACES, ROUND_HALF_UP)
        if amount <= 0:
            raise ValueError("Сумма операции должна быть положительной")
        return amount

    @staticmethod
    def _validate_withdraw(account: Account, amount: Decimal) -> str | None:
        if account.is_blocked:
            return "Счёт заблокирован"
        if not account.can_spend(amount):
            return "Недостаточно средств"
        if amount > account.daily_limit:
            return "Превышен дневной лимит операций"
        return None

    def block_account(self, user: User, account_id: str) -> None:
        self.auth.authorize(user, "block_account")
        self.get_account(account_id).is_blocked = True
