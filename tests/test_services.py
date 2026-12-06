"""Модульные тесты бизнес-логики (запуск: python -m unittest discover tests)."""

import unittest
from decimal import Decimal

from fintech.security import AuthService, hash_password, verify_password
from fintech.services import AccountService


class SecurityTests(unittest.TestCase):
    def test_password_hashing(self):
        stored = hash_password("Secret123!")
        self.assertNotIn("Secret123!", stored)
        self.assertTrue(verify_password("Secret123!", stored))
        self.assertFalse(verify_password("WrongPass1", stored))

    def test_registration_validation(self):
        auth = AuthService()
        auth.register("u1", "password1")
        with self.assertRaises(ValueError):
            auth.register("u1", "password2")          # дубликат логина
        with self.assertRaises(ValueError):
            auth.register("u2", "123")                # короткий пароль


class AccountServiceTests(unittest.TestCase):
    def setUp(self):
        self.auth = AuthService()
        self.service = AccountService(self.auth)
        self.alice = self.auth.register("alice", "alice_password")
        self.bob = self.auth.register("bob", "bob_password_1")
        self.acc_a = self.service.open_account(self.alice)
        self.acc_b = self.service.open_account(self.bob)

    def test_deposit_and_balance(self):
        self.service.deposit(self.alice, self.acc_a.id, Decimal("1000.00"))
        self.assertEqual(self.service.balance(self.alice, self.acc_a.id), Decimal("1000.00"))

    def test_non_positive_amount_rejected(self):
        with self.assertRaises(ValueError):
            self.service.deposit(self.alice, self.acc_a.id, Decimal("-100"))

    def test_transfer_moves_money_with_fee(self):
        self.service.deposit(self.alice, self.acc_a.id, Decimal("10000.00"))
        self.service.transfer(self.alice, self.acc_a.id, self.acc_b.id, Decimal("1000.00"))
        # комиссия 0,5% = 5.00 -> списывается 1005.00
        self.assertEqual(self.service.balance(self.alice, self.acc_a.id), Decimal("8995.00"))
        self.assertEqual(self.service.balance(self.bob, self.acc_b.id), Decimal("1000.00"))

    def test_transfer_insufficient_funds(self):
        with self.assertRaises(ValueError):
            self.service.transfer(self.alice, self.acc_a.id, self.acc_b.id, Decimal("10.00"))

    def test_daily_limit(self):
        self.service.deposit(self.alice, self.acc_a.id, Decimal("200000.00"))
        with self.assertRaises(ValueError):
            self.service.withdraw(self.alice, self.acc_a.id, Decimal("160000.00"))

    def test_block_account_by_admin(self):
        admin = self.auth.register("admin", "admin_password_123", role="admin")
        self.service.block_account(admin, self.acc_a.id)
        with self.assertRaises(ValueError):
            self.service.deposit(self.alice, self.acc_a.id, Decimal("100.00"))

    def test_audit_requires_permission(self):
        self.service.deposit(self.alice, self.acc_a.id, Decimal("100.00"))
        with self.assertRaises(PermissionError):
            self.service.audit_log(self.alice)        # клиент не может смотреть аудит
        admin = self.auth.register("admin", "admin_password_123", role="admin")
        self.assertEqual(len(self.service.audit_log(admin)), 1)


if __name__ == "__main__":
    unittest.main()
