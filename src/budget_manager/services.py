from .validation import validate_transaction


def add_transaction(transactions, transaction):
    validate_transaction(transaction)

    for existing in transactions:
        if existing.id == transaction.id:
            raise ValueError("Transaction ID already exists.")

    transactions.append(transaction)
    return transactions


def calculate_summary(transactions):
    total_income = sum(
        t.amount for t in transactions if t.kind == "income"
    )

    total_expenses = sum(
        t.amount for t in transactions if t.kind == "expense"
    )

    balance = total_income - total_expenses

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "balance": balance
    }


def filter_by_category(transactions, category):
    return [
        t for t in transactions
        if t.category == category
    ]
