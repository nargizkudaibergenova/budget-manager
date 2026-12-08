import argparse


from pathlib import Path

from .analysis import (
    load_transactions as load_csv_transactions,
    validate_transactions,
    get_overview,
    get_monthly_summary,
    get_category_ranking,
    get_category_percentages,
    filter_transactions,
    export_transactions,
)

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


    # Pandas analysis commands
    commands.add_parser("overview")
    commands.add_parser("monthly")
    commands.add_parser("ranking")
    commands.add_parser("percentages")

    # Filter CSV transactions
    csv_filter = commands.add_parser("filter-csv")
    csv_filter.add_argument("--category", default=None)
    csv_filter.add_argument("--month", default=None)

    # Export transactions
    export_cmd = commands.add_parser("export")
    export_cmd.add_argument("output")
    export_cmd.add_argument("--month", default=None)
    export_cmd.add_argument("--category", default=None)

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

        elif args.command == "overview":
            df = load_csv_transactions("data/sample_transactions.csv")
            valid, invalid = validate_transactions(df)
            print(get_overview(valid).to_string(index=False))

        elif args.command == "monthly":
            df = load_csv_transactions("data/sample_transactions.csv")
            valid, invalid = validate_transactions(df)
            print(get_monthly_summary(valid).to_string(index=False))

        elif args.command == "ranking":
            df = load_csv_transactions("data/sample_transactions.csv")
            valid, invalid = validate_transactions(df)
            print(get_category_ranking(valid).to_string(index=False))

        elif args.command == "percentages":
            df = load_csv_transactions("data/sample_transactions.csv")
            valid, invalid = validate_transactions(df)
            print(get_category_percentages(valid).to_string(index=False))

        elif args.command == "filter-csv":
            df = load_csv_transactions("data/sample_transactions.csv")
            valid, invalid = validate_transactions(df)
            results = filter_transactions(
                valid,
                category=args.category,
                month=args.month
            )
            print(results.to_string(index=False))

        elif args.command == "export":
            df = load_csv_transactions("data/sample_transactions.csv")
            valid, invalid = validate_transactions(df)
            results = filter_transactions(
                valid,
                category=args.category,
                month=args.month
            )
            export_transactions(results, args.output)
            print(f"Export successful! Exported {len(results)} rows.")

    except (ValueError, OSError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
