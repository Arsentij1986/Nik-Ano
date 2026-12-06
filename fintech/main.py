"""Демонстрация работы платёжного ядра (CLI)."""

from decimal import Decimal

from .security import AuthService
from .services import AccountService


def main() -> None:
    auth = AuthService()
    service = AccountService(auth)

    print("=== Финтех-ядро: демо ===")
    admin = auth.register("admin", "admin_password_123", role="admin")
    alice = auth.register("alice", "alice_password")
    bob = auth.register("bob", "bob_password_1")

    acc_alice = service.open_account(alice)
    acc_bob = service.open_account(bob)

    service.deposit(admin, acc_alice.id, Decimal("100000.00"))
    print(f"Баланс Alice: {service.balance(alice, acc_alice.id)} RUB")

    service.transfer(alice, acc_alice.id, acc_bob.id, Decimal("25000.00"))
    print(f"Баланс Alice после перевода: {service.balance(alice, acc_alice.id)} RUB")
    print(f"Баланс Bob: {service.balance(bob, acc_bob.id)} RUB")

    # Попытка превышения лимита
    try:
        service.withdraw(alice, acc_alice.id, Decimal("999999.00"))
    except ValueError as exc:
        print(f"Отклонено контролем: {exc}")

    # Аудит
    print("\nЖурнал операций (последние 5):")
    for entry in service.audit_log(admin)[-5:]:
        print(f"  {entry['type']:<10} {entry['amount']:>10}  {entry['status']}")


if __name__ == "__main__":
    main()
