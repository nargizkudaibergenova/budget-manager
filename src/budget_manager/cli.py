import argparse

from .models import Transaction
from .services import add_transaction, calculate_summary, filter_by_category
from .storage import load_transactions, save_transactions


DATA_FILE = "data/transactions.json"


def main():
    parser = argparse.ArgumentParser(
        description="Personal Budget Manager"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Add transaction command
    add = commands.add_parser("add")
    add.add_argument("id")
    add.add_argument("date")
    add.add_argument("kind")
    add.add_argument("category")
    add.add_argument("amount", type=float)
    add.add_argument("currency")

    # List transactions command
    commands.add_parser("list")

    # Summary command
    commands.add_parser("summary")

    # Filter command
    filter_cmd = commands.add_parser("filter")
    filter_cmd.add_argument("category")

    args = parser.parse_args()

    try:
        transactions = load_transactions(DATA_FILE)

        if args.command == "add":
            transaction = Transaction(
                args.id,
                args.date,
                args.kind,
                args.category,
                args.amount,
                args.currency
            )

            add_transaction(transactions, transaction)
            save_transactions(transactions, DATA_FILE)

            print("Transaction added successfully!")

        elif args.command == "list":
            for t in transactions:
                print(
                    f"{t.id} | {t.date} | {t.kind} | "
                    f"{t.category} | {t.amount:.2f} {t.currency}"
                )

        elif args.command == "summary":
            summary = calculate_summary(transactions)

            print(f"Total income: {summary['total_income']:.2f}")
            print(f"Total expenses: {summary['total_expenses']:.2f}")
            print(f"Balance: {summary['balance']:.2f}")

        elif args.command == "filter":
            results = filter_by_category(
                transactions,
                args.category
            )

            for t in results:
                print(t)

    except (ValueError, OSError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
