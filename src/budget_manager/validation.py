from datetime import datetime

ALLOWED_CATEGORIES = [
    "food",
    "transport",
    "housing",
    "entertainment",
    "health",
    "education",
    "shopping",
    "other"
]


def validate_transaction(transaction):

    if not transaction.id:
        raise ValueError("Transaction ID is required.")

    if transaction.kind not in ["income", "expense"]:
        raise ValueError("Kind must be income or expense.")

    if transaction.amount <= 0:
        raise ValueError("Amount must be greater than 0.")

    if transaction.category not in ALLOWED_CATEGORIES:
        raise ValueError("Unknown transaction category.")

    try:
        datetime.strptime(transaction.date, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Date must follow YYYY-MM-DD format.")

    if len(transaction.currency) != 3 or not transaction.currency.isalpha():
        raise ValueError("Currency must be a three-letter ISO code.")

    return True