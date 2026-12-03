"""Simple unit tests. Run with:  python -m unittest -v   (inside the bank folder)"""

import os
import tempfile
import unittest

from exceptions import InsufficientBalance
from models import Account, SavingsAccount
from storage import load_accounts, save_accounts


class TestAccount(unittest.TestCase):
    def setUp(self):
        self.acc = Account("A1", "Test User", 1000)

    def test_deposit(self):
        self.acc.deposit(500)
        self.assertEqual(self.acc.balance, 1500)
        self.assertEqual(self.acc.transactions[-1]["type"], "deposit")
        self.assertEqual(self.acc.transactions[-1]["balance_after"], 1500)

    def test_deposit_must_be_positive(self):
        with self.assertRaises(ValueError):
            self.acc.deposit(0)
        with self.assertRaises(ValueError):
            self.acc.deposit(-50)

    def test_withdraw(self):
        self.acc.withdraw(400)
        self.assertEqual(self.acc.balance, 600)
        self.assertEqual(self.acc.transactions[-1]["type"], "withdraw")

    def test_withdraw_insufficient_balance(self):
        with self.assertRaises(InsufficientBalance) as ctx:
            self.acc.withdraw(5000)
        self.assertEqual(ctx.exception.balance, 1000)
        self.assertEqual(ctx.exception.requested, 5000)
        self.assertEqual(self.acc.balance, 1000)      # unchanged
        self.assertEqual(len(self.acc.transactions), 0)

    def test_transfer(self):
        other = Account("A2", "Other User", 200)
        self.acc.transfer(other, 300)
        self.assertEqual(self.acc.balance, 700)
        self.assertEqual(other.balance, 500)
        self.assertEqual(self.acc.transactions[-1]["type"], "transfer_out")
        self.assertEqual(other.transactions[-1]["type"], "transfer_in")

    def test_transfer_insufficient_changes_nothing(self):
        other = Account("A2", "Other User", 200)
        with self.assertRaises(InsufficientBalance):
            self.acc.transfer(other, 5000)
        self.assertEqual(self.acc.balance, 1000)
        self.assertEqual(other.balance, 200)

    def test_transfer_to_same_account(self):
        with self.assertRaises(ValueError):
            self.acc.transfer(self.acc, 100)

    def test_mini_statement(self):
        for _ in range(7):
            self.acc.deposit(10)
        stmt = self.acc.mini_statement()          # default n = 5
        self.assertEqual(len(stmt["transactions"]), 5)
        self.assertEqual(stmt["balance"], 1070)
        self.assertEqual(len(self.acc.mini_statement(2)["transactions"]), 2)


class TestSavingsAccount(unittest.TestCase):
    def setUp(self):
        self.sav = SavingsAccount("S1", "Saver", 1000, interest_rate=6)

    def test_is_an_account(self):
        self.assertIsInstance(self.sav, Account)

    def test_minimum_balance_enforced(self):
        self.sav.withdraw(500)                    # leaves exactly 500: allowed
        self.assertEqual(self.sav.balance, 500)
        with self.assertRaises(InsufficientBalance) as ctx:
            self.sav.withdraw(1)                  # would drop below 500
        self.assertEqual(ctx.exception.minimum_balance, 500)

    def test_transfer_respects_minimum_balance(self):
        other = Account("A2", "Other", 0)
        with self.assertRaises(InsufficientBalance):
            self.sav.transfer(other, 600)
        self.assertEqual(other.balance, 0)

    def test_calculate_interest(self):
        # 1000 x 6% = 60 for a year, 30 for six months
        self.assertEqual(self.sav.calculate_interest(), 60)
        self.assertEqual(self.sav.calculate_interest(6), 30)

    def test_add_interest(self):
        self.sav.add_interest(12)
        self.assertEqual(self.sav.balance, 1060)
        self.assertEqual(self.sav.transactions[-1]["type"], "interest")


class TestStorage(unittest.TestCase):
    def test_round_trip(self):
        basic = Account("A1", "Basic User", 100)
        basic.deposit(50)
        savings = SavingsAccount("S1", "Saver", 2000, interest_rate=5.5)
        savings.withdraw(100)
        accounts = {"A1": basic, "S1": savings}

        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "accounts.json")
            save_accounts(accounts, path)
            loaded = load_accounts(path)

        self.assertIs(type(loaded["A1"]), Account)
        self.assertIs(type(loaded["S1"]), SavingsAccount)
        self.assertEqual(loaded["A1"].balance, 150)
        self.assertEqual(loaded["S1"].interest_rate, 5.5)
        self.assertEqual(loaded["S1"].transactions, savings.transactions)

    def test_missing_file_gives_empty_dict(self):
        self.assertEqual(load_accounts("no_such_file.json"), {})

    def test_sample_data_is_consistent(self):
        """Every account's balance must match its last transaction."""
        for acc in load_accounts().values():
            self.assertTrue(3 <= len(acc.transactions) <= 6)
            self.assertEqual(acc.balance, acc.transactions[-1]["balance_after"])


if __name__ == "__main__":
    unittest.main()
