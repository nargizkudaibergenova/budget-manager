from pathlib import Path
import math

import pandas as pd

from .validation import ALLOWED_CATEGORIES

REQUIRED_COLUMNS = [
    "id",
    "date",
    "kind",
    "category",
    "amount",
    "currency",
]


def load_transactions(csv_path: str | Path) -> pd.DataFrame:
    """Load transactions from a CSV file."""
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    except pd.errors.EmptyDataError:
        raise ValueError("The CSV file is empty.")

    missing_columns = set(REQUIRED_COLUMNS) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    if df.empty:
        raise ValueError("The CSV dataset contains no transactions.")

    return df


def validate_transactions(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separate valid and invalid transactions, explaining each error."""

    working = df.copy()
    errors = [[] for _ in range(len(working))]

    def record(mask, message):
        for position in range(len(working)):
            if bool(mask.iloc[position]):
                errors[position].append(message)

    # 1. Check transaction IDs
    empty_ids = (
        working["id"].isna()
        | working["id"].astype("string").str.strip().eq("")
    )
    record(empty_ids, "Transaction ID is missing")

    duplicate_ids = (
        working["id"].notna()
        & working["id"].duplicated(keep=False)
    )
    record(duplicate_ids, "Duplicate transaction ID")

    # 2. Check transaction kind
    record(
        ~working["kind"].isin(["income", "expense"]),
        "Kind must be income or expense"
    )

    # 3. Check category
    record(
        ~working["category"].isin(ALLOWED_CATEGORIES),
        "Unknown category"
    )

    # 4. Check amount
    amounts = pd.to_numeric(working["amount"], errors="coerce")

    finite_amounts = amounts.map(
        lambda value: pd.notna(value) and math.isfinite(value)
    )

    record(
        ~finite_amounts | amounts.le(0),
        "Amount must be positive and finite"
    )

    # 5. Check date
    dates = pd.to_datetime(
        working["date"],
        format="%Y-%m-%d",
        errors="coerce"
    )

    record(dates.isna(), "Invalid date; expected YYYY-MM-DD")

    # 6. Check currency
    valid_currency = (
        working["currency"]
        .astype("string")
        .str.fullmatch(r"[A-Za-z]{3}", na=False)
    )

    record(~valid_currency, "Currency must be a three-letter code")

    # 7. Separate valid and invalid records
    error_series = pd.Series(
        ["; ".join(row_errors) for row_errors in errors],
        index=working.index,
        dtype="string"
    )

    valid_mask = error_series.eq("")

    valid_df = working.loc[valid_mask].copy()
    valid_df["amount"] = amounts.loc[valid_mask].astype(float)
    valid_df["date"] = dates.loc[valid_mask]

    invalid_df = working.loc[~valid_mask].copy()
    invalid_df["validation_errors"] = error_series.loc[~valid_mask]

    return valid_df, invalid_df

def get_overview(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate income, expenses and balance by currency."""

    overview = df.pivot_table(
        index="currency",
        columns="kind",
        values="amount",
        aggfunc="sum",
        fill_value=0
    )

    if "income" not in overview.columns:
        overview["income"] = 0

    if "expense" not in overview.columns:
        overview["expense"] = 0

    overview["balance"] = overview["income"] - overview["expense"]

    return overview.reset_index()

def get_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate monthly income, expenses and balance by currency."""

    working = df.copy()

    working["date"] = pd.to_datetime(working["date"])
    working["month"] = working["date"].dt.to_period("M")

    summary = (
        working.groupby(["currency", "month", "kind"])["amount"]
        .sum()
        .unstack(fill_value=0)
        .reset_index()
    )

    if "income" not in summary.columns:
        summary["income"] = 0

    if "expense" not in summary.columns:
        summary["expense"] = 0

    summary["balance"] = summary["income"] - summary["expense"]

    return summary.sort_values(["currency", "month"])


def get_category_ranking(df: pd.DataFrame) -> pd.DataFrame:
    """Rank expense categories by total spending."""

    expenses = df[df["kind"] == "expense"].copy()

    ranking = (
        expenses.groupby(["currency", "category"])["amount"]
        .sum()
        .reset_index()
    )

    ranking = ranking.rename(columns={"amount": "total_spent"})

    return ranking.sort_values(
        ["currency", "total_spent"],
        ascending=[True, False]
    )


def get_category_percentages(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate each category's percentage of total expenses."""

    ranking = get_category_ranking(df)

    ranking["percentage"] = (
        ranking["total_spent"]
        / ranking.groupby("currency")["total_spent"].transform("sum")
        * 100
    )

    return ranking


def filter_transactions(
    df: pd.DataFrame,
    month: str | None = None,
    category: str | None = None
) -> pd.DataFrame:
    """Filter transactions by month and/or category."""

    filtered = df.copy()

    if month is not None:
        dates = pd.to_datetime(filtered["date"])
        filtered = filtered.loc[
            dates.dt.to_period("M").astype(str) == month
        ]

    if category is not None:
        filtered = filtered.loc[
            filtered["category"] == category
        ]

    return filtered.reset_index(drop=True)


def export_transactions(
    df: pd.DataFrame,
    output_path: str | Path
) -> None:
    """Export transactions to a CSV file."""
    df.to_csv(output_path, index=False)
