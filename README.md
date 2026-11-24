# Interactive Personal Budget Manager

## Description
A Python command-line application for managing personal income
and expenses.

## Requirements
Python 3.10 or later. No external packages required.

## Setup
Open the project root directory in the terminal.

## Run
Add a transaction:
python3 -m src.budget_manager.cli add T001 2026-09-04 expense food 18.50 EUR

List transactions:
python3 -m src.budget_manager.cli list

View summary:
python3 -m src.budget_manager.cli summary

Filter transactions:
python3 -m src.budget_manager.cli filter food

## Tests
Run:
python3 -m unittest discover -s tests -v

## Data
Transactions are stored in data/transactions.json.
Sample records are provided in data/sample_transactions.csv.

## Known Limitations
The application currently supports one currency per transaction
but does not perform currency conversion.
