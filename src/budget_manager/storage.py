import json
from pathlib import Path
from dataclasses import asdict

from .models import Transaction
from .validation import validate_transaction


def save_transactions(transactions, filename):
    path = Path(filename)

    data = [asdict(t) for t in transactions]

    path.write_text(json.dumps(data, indent=4))


def load_transactions(filename):
    path = Path(filename)

    if not path.exists():
        return []

    data = json.loads(path.read_text())

    transactions = []

    for item in data:
        transaction = Transaction(**item)
        validate_transaction(transaction)
        transactions.append(transaction)

    return transactions
