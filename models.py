"""Account and SavingsAccount classes."""

from datetime import datetime

from exceptions import InsufficientBalance


class Account:
    """A basic bank account with deposit, withdraw and transfer."""

    account_type = "basic"  # saved in JSON so we can rebuild the right class

    def __init__(self, acc_no, holder, balance=0.0, transactions=None):
        self.acc_no = acc_no
        self.holder = holder
        self.balance = balance
        self.transactions = transactions if transactions is not None else []

    # ---------- helpers ----------
    @staticmethod
    def _check_amount(amount):
        """Amount must be a positive, finite number (this also rejects nan/inf)."""
        if not (0 < amount < float("inf")):
            raise ValueError("Amount must be greater than zero.")

    def _log(self, tx_type, amount, note=""):
        """Append one transaction record. Called after every balance change."""
        self.transactions.append({
            "type": tx_type,
            "amount": amount,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "balance_after": self.balance,
            "note": note,
        })

    # ---------- operations ----------
    def deposit(self, amount, tx_type="deposit", note=""):
        """Add money to the account. Amount must be > 0."""
        self._check_amount(amount)
        self.balance = round(self.balance + amount, 2)
        self._log(tx_type, amount, note)

    def withdraw(self, amount, tx_type="withdraw", note=""):
        """Take money out. Raises InsufficientBalance if amount > balance."""
        self._check_amount(amount)
        if amount > self.balance:
            raise InsufficientBalance(self.balance, amount)
        self.balance = round(self.balance - amount, 2)
        self._log(tx_type, amount, note)

    def transfer(self, to_account, amount):
        """Move money to another account by reusing withdraw and deposit."""
        if to_account.acc_no == self.acc_no:
            raise ValueError("Cannot transfer to the same account.")
        # withdraw runs first: if it fails, nothing is deposited
        self.withdraw(amount, "transfer_out", f"Transfer to {to_account.acc_no}")
        to_account.deposit(amount, "transfer_in", f"Transfer from {self.acc_no}")

    def mini_statement(self, n=5):
        """Return the last n transactions and the current balance."""
        return {
            "acc_no": self.acc_no,
            "holder": self.holder,
            "transactions": self.transactions[-n:],
            "balance": self.balance,
        }

    def to_dict(self):
        """Convert the account to a plain dict that can be saved as JSON."""
        return {
            "type": self.account_type,
            "acc_no": self.acc_no,
            "holder": self.holder,
            "balance": self.balance,
            "transactions": self.transactions,
        }


class SavingsAccount(Account):
    """Savings account: earns interest and must keep a minimum balance."""

    account_type = "savings"
    MIN_BALANCE = 500

    def __init__(self, acc_no, holder, balance=0.0, transactions=None,
                 interest_rate=4.0):
        super().__init__(acc_no, holder, balance, transactions)
        self.interest_rate = interest_rate  # percent per year

    def withdraw(self, amount, tx_type="withdraw", note=""):
        """Overrides Account.withdraw: balance cannot drop below MIN_BALANCE."""
        self._check_amount(amount)
        if self.balance - amount < self.MIN_BALANCE:
            raise InsufficientBalance(self.balance, amount, self.MIN_BALANCE)
        super().withdraw(amount, tx_type, note)  # normal withdraw does the rest

    def calculate_interest(self, months=12):
        """Simple interest = balance x rate/100 x months/12."""
        return round(self.balance * self.interest_rate / 100 * months / 12, 2)

    def add_interest(self, months=12):
        """Credit the interest to the balance and log an 'interest' record."""
        interest = self.calculate_interest(months)
        self.deposit(interest, "interest", f"Interest for {months} month(s)")
        return interest

    def to_dict(self):
        data = super().to_dict()
        data["interest_rate"] = self.interest_rate
        return data
