"""Load and save accounts as JSON."""

import json
import os

from models import Account, SavingsAccount

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "data", "accounts.json")


def save_accounts(accounts, path=DATA_FILE):
    """Save a dict {acc_no: Account} to a JSON file."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    data = {"accounts": [acc.to_dict() for acc in accounts.values()]}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_accounts(path=DATA_FILE):
    """Read the JSON file and rebuild Account / SavingsAccount objects.

    Returns an empty dict if the file does not exist yet.
    """
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    accounts = {}
    for item in data.get("accounts", []):
        if item["type"] == "savings":
            acc = SavingsAccount(item["acc_no"], item["holder"], item["balance"],
                                 item["transactions"], item["interest_rate"])
        else:
            acc = Account(item["acc_no"], item["holder"], item["balance"],
                          item["transactions"])
        accounts[acc.acc_no] = acc
    return accounts
