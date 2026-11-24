import tempfile
from src.budget_manager.storage import save_transactions, load_transactions

import unittest

from src.budget_manager.models import Transaction
from src.budget_manager.validation import validate_transaction
from src.budget_manager.services import calculate_summary, add_transaction


class TestBudgetManager(unittest.TestCase):

    def test_valid_transaction(self):
        transaction = Transaction(
            "T001", "2026-09-04", "expense",
            "food", 18.50, "EUR"
        )
        self.assertTrue(validate_transaction(transaction))

    def test_negative_amount_rejected(self):
        transaction = Transaction(
            "T002", "2026-09-04", "expense",
            "food", -10, "EUR"
        )
        with self.assertRaises(ValueError):
            validate_transaction(transaction)

    def test_unknown_category_rejected(self):
        transaction = Transaction(
            "T003", "2026-09-04", "expense",
            "unknown", 10, "EUR"
        )
        with self.assertRaises(ValueError):
            validate_transaction(transaction)

    def test_summary(self):
        transactions = [
            Transaction("T001", "2026-09-04", "income",
                        "other", 1000, "EUR"),
            Transaction("T002", "2026-09-04", "expense",
                        "food", 200, "EUR")
        ]

        summary = calculate_summary(transactions)

        self.assertEqual(summary["total_income"], 1000)
        self.assertEqual(summary["total_expenses"], 200)
        self.assertEqual(summary["balance"], 800)

    def test_save_and_load_transaction(self):
        transaction = Transaction(
            "T010", "2026-09-04", "expense",
            "food", 18.50, "EUR"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            filename = temp_dir + "/transactions.json"

            save_transactions([transaction], filename)
            loaded = load_transactions(filename)

            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].id, "T010")
            self.assertEqual(loaded[0].amount, 18.50)

if __name__ == "__main__":
    unittest.main()