"""
Bank Account Management System - Data Analytics Module

Reads the existing JSON account database, processes transactions with Pandas
and NumPy, prints summary insights, and saves three charts.
Run: python analytics.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "accounts.json"
OUTPUT_DIR = BASE_DIR / "visualizations"


def load_data(path=DATA_FILE):
    """Load accounts and convert account/transaction records into DataFrames."""
    with open(path, "r", encoding="utf-8") as file:
        raw = json.load(file)

    account_rows = []
    transaction_rows = []

    for account in raw.get("accounts", []):
        account_rows.append({
            "acc_no": account["acc_no"],
            "holder": account["holder"],
            "account_type": account["type"],
            "balance": float(account["balance"]),
            "interest_rate": float(account.get("interest_rate", 0)),
        })
        for transaction in account.get("transactions", []):
            transaction_rows.append({
                "acc_no": account["acc_no"],
                "holder": account["holder"],
                "account_type": account["type"],
                "type": transaction["type"],
                "amount": float(transaction["amount"]),
                "date": pd.to_datetime(transaction["date"], errors="coerce"),
                "balance_after": float(transaction["balance_after"]),
            })

    accounts_df = pd.DataFrame(account_rows)
    transactions_df = pd.DataFrame(transaction_rows)

    if not accounts_df.empty:
        accounts_df = accounts_df.drop_duplicates(subset=["acc_no"])
        accounts_df["balance"] = pd.to_numeric(accounts_df["balance"], errors="coerce")
        accounts_df = accounts_df.dropna(subset=["balance"])

    if not transactions_df.empty:
        transactions_df["amount"] = pd.to_numeric(
            transactions_df["amount"], errors="coerce"
        )
        transactions_df = transactions_df.dropna(subset=["amount", "date"])
        transactions_df = transactions_df[transactions_df["amount"] > 0]

    return accounts_df, transactions_df


def calculate_summary(accounts, transactions):
    """Calculate key banking metrics using Pandas and NumPy."""
    total_balance = float(np.sum(accounts["balance"])) if not accounts.empty else 0.0
    total_deposits = float(
        transactions.loc[transactions["type"] == "deposit", "amount"].sum()
    ) if not transactions.empty else 0.0
    total_withdrawals = float(
        transactions.loc[transactions["type"] == "withdraw", "amount"].sum()
    ) if not transactions.empty else 0.0

    type_counts = accounts["account_type"].value_counts().to_dict()
    average_balance = float(np.mean(accounts["balance"])) if not accounts.empty else 0.0

    return {
        "account_count": len(accounts),
        "transaction_count": len(transactions),
        "total_balance": total_balance,
        "total_deposits": total_deposits,
        "total_withdrawals": total_withdrawals,
        "average_balance": average_balance,
        "account_type_counts": type_counts,
    }


def explain_insights(accounts, transactions, summary):
    """Print three data-backed insights from the loaded sample dataset."""
    print("\n========== BANKING DATA ANALYSIS ==========")
    print(f"Total accounts          : {summary['account_count']}")
    print(f"Total transactions      : {summary['transaction_count']}")
    print(f"Combined account balance: Rs.{summary['total_balance']:,.2f}")
    print(f"Total deposit entries   : Rs.{summary['total_deposits']:,.2f}")
    print(f"Total withdrawal entries: Rs.{summary['total_withdrawals']:,.2f}")
    print(f"Average account balance : Rs.{summary['average_balance']:,.2f}")

    if accounts.empty:
        print("No account data is available for insights.")
        return

    highest = accounts.loc[accounts["balance"].idxmax()]
    lowest = accounts.loc[accounts["balance"].idxmin()]
    print("\n--- THREE KEY INSIGHTS ---")
    print(
        f"1. Highest balance: {highest['holder']} ({highest['acc_no']}) "
        f"has Rs.{highest['balance']:,.2f}."
    )
    print(
        f"2. Lowest balance: {lowest['holder']} ({lowest['acc_no']}) "
        f"has Rs.{lowest['balance']:,.2f}."
    )

    if not transactions.empty:
        activity = transactions.groupby("type")["amount"].sum().sort_values(ascending=False)
        busiest_type = transactions["type"].value_counts().idxmax()
        print(
            f"3. Most frequent transaction type is '{busiest_type}' "
            f"({int(transactions['type'].value_counts().iloc[0])} records). "
            f"The largest total transaction value by category is "
            f"'{activity.index[0]}' at Rs.{activity.iloc[0]:,.2f}."
        )
    else:
        print("3. No transaction records are available for transaction insights.")


def create_charts(accounts, transactions):
    """Create three labelled charts and save them in the visualizations folder."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if not accounts.empty:
        ordered = accounts.sort_values("balance", ascending=False)
        plt.figure(figsize=(10, 6))
        plt.bar(ordered["holder"], ordered["balance"])
        plt.title("Account Balance by Customer")
        plt.xlabel("Account Holder")
        plt.ylabel("Balance (Rs.)")
        plt.xticks(rotation=35, ha="right")
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / "account_balance.png", dpi=160)
        plt.close()

        comparison = accounts.groupby("account_type")["balance"].mean()
        plt.figure(figsize=(7, 5))
        plt.bar(comparison.index, comparison.values)
        plt.title("Average Balance by Account Type")
        plt.xlabel("Account Type")
        plt.ylabel("Average Balance (Rs.)")
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / "account_comparison.png", dpi=160)
        plt.close()

    if not transactions.empty:
        totals = transactions.groupby("type")["amount"].sum().sort_values(ascending=False)
        plt.figure(figsize=(9, 5))
        plt.bar(totals.index, totals.values)
        plt.title("Total Transaction Amount by Type")
        plt.xlabel("Transaction Type")
        plt.ylabel("Total Amount (Rs.)")
        plt.xticks(rotation=25, ha="right")
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / "transaction_analysis.png", dpi=160)
        plt.close()

    print(f"\nCharts saved in: {OUTPUT_DIR}")


def main():
    accounts, transactions = load_data()
    if accounts.empty:
        print("No account records found. Add data to data/accounts.json first.")
        return
    summary = calculate_summary(accounts, transactions)
    explain_insights(accounts, transactions, summary)
    create_charts(accounts, transactions)


if __name__ == "__main__":
    main()
