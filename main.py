"""Menu-driven command line interface for the Bank Account Management System."""

from exceptions import InsufficientBalance
from models import Account, SavingsAccount
from storage import load_accounts, save_accounts

MENU = """
===== Bank Account Management System =====
1. Create account
2. Deposit
3. Withdraw
4. Transfer
5. Mini statement
6. Add interest (savings only)
7. Exit
"""


def read_amount(prompt):
    """Read a number from the user, or raise a friendly ValueError."""
    try:
        return float(input(prompt).strip())
    except ValueError:
        raise ValueError("Please enter a valid number.")


def find_account(accounts, prompt="Account number: "):
    """Ask for an account number and return that account."""
    acc_no = input(prompt).strip().upper()
    if acc_no not in accounts:
        raise ValueError(f"Account '{acc_no}' not found.")
    return accounts[acc_no]


def new_acc_no(accounts):
    """Next free account number, like ACC1009."""
    n = 1001
    while f"ACC{n}" in accounts:
        n += 1
    return f"ACC{n}"


def create_account(accounts):
    kind = input("Account type (1 = Basic, 2 = Savings): ").strip()
    if kind not in ("1", "2"):
        raise ValueError("Please choose 1 or 2.")
    holder = input("Holder name: ").strip()
    if not holder:
        raise ValueError("Holder name cannot be empty.")
    opening = read_amount("Opening deposit (Rs.): ")

    acc_no = new_acc_no(accounts)
    if kind == "2":
        if opening < SavingsAccount.MIN_BALANCE:
            raise ValueError(f"Savings accounts need at least "
                             f"Rs.{SavingsAccount.MIN_BALANCE} to open.")
        rate_text = input("Interest rate % per year (press Enter for 4): ").strip()
        rate = float(rate_text) if rate_text else 4.0
        if rate < 0:
            raise ValueError("Interest rate cannot be negative.")
        account = SavingsAccount(acc_no, holder, interest_rate=rate)
    else:
        account = Account(acc_no, holder)

    account.deposit(opening, note="Opening deposit")
    accounts[acc_no] = account          # added only after everything succeeded
    save_accounts(accounts)
    print(f"Account created. Account number: {acc_no}")


def do_deposit(accounts):
    account = find_account(accounts)
    amount = read_amount("Amount to deposit (Rs.): ")
    account.deposit(amount, note="Cash deposit")
    save_accounts(accounts)
    print(f"Deposited Rs.{amount:.2f}. New balance: Rs.{account.balance:.2f}")


def do_withdraw(accounts):
    account = find_account(accounts)
    amount = read_amount("Amount to withdraw (Rs.): ")
    account.withdraw(amount, note="Cash withdrawal")
    save_accounts(accounts)
    print(f"Withdrew Rs.{amount:.2f}. New balance: Rs.{account.balance:.2f}")


def do_transfer(accounts):
    sender = find_account(accounts, "From account number: ")
    receiver = find_account(accounts, "To account number: ")
    amount = read_amount("Amount to transfer (Rs.): ")
    sender.transfer(receiver, amount)
    save_accounts(accounts)
    print(f"Transferred Rs.{amount:.2f} from {sender.acc_no} to {receiver.acc_no}.")
    print(f"{sender.acc_no} balance: Rs.{sender.balance:.2f}")


def show_statement(accounts):
    account = find_account(accounts)
    stmt = account.mini_statement()
    print(f"\nMini statement - {stmt['holder']} ({stmt['acc_no']})")
    print(f"{'Date':<20}{'Type':<14}{'Amount':>12}{'Balance':>14}")
    print("-" * 60)
    for t in stmt["transactions"]:
        print(f"{t['date']:<20}{t['type']:<14}{t['amount']:>12.2f}"
              f"{t['balance_after']:>14.2f}")
    print("-" * 60)
    print(f"Current balance: Rs.{stmt['balance']:.2f}")


def do_interest(accounts):
    account = find_account(accounts)
    if not isinstance(account, SavingsAccount):
        raise ValueError("Interest is only available for savings accounts.")
    months_text = input("Months (press Enter for 12): ").strip()
    try:
        months = int(months_text) if months_text else 12
    except ValueError:
        raise ValueError("Months must be a whole number.")
    if months <= 0:
        raise ValueError("Months must be greater than zero.")
    interest = account.add_interest(months)
    save_accounts(accounts)
    print(f"Interest of Rs.{interest:.2f} added. "
          f"New balance: Rs.{account.balance:.2f}")


def main():
    accounts = load_accounts()
    actions = {"1": create_account, "2": do_deposit, "3": do_withdraw,
               "4": do_transfer, "5": show_statement, "6": do_interest}

    while True:
        print(MENU)
        try:
            choice = input("Choose an option (1-7): ").strip()
            if choice == "7":
                print("Thank you for banking with us. Goodbye!")
                break
            if choice not in actions:
                print("Invalid option. Please choose 1 to 7.")
                continue
            actions[choice](accounts)
        except InsufficientBalance as error:
            print(f"Transaction failed. {error}")
        except ValueError as error:
            print(f"Error: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break


if __name__ == "__main__":
    main()
