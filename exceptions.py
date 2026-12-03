"""Custom exceptions for the Bank Account Management System."""


class InsufficientBalance(Exception):
    """Raised when a withdrawal or transfer is not allowed by the balance.

    It carries the balance and the requested amount so the caller
    (for example the menu in main.py) can show a clear message.
    """

    def __init__(self, balance, requested, minimum_balance=0):
        self.balance = balance
        self.requested = requested
        self.minimum_balance = minimum_balance

        message = (f"Insufficient balance: requested Rs.{requested:.2f}, "
                   f"but balance is only Rs.{balance:.2f}.")
        if minimum_balance:
            # Savings accounts must keep a minimum balance
            allowed = max(balance - minimum_balance, 0)
            message = (f"Insufficient balance: requested Rs.{requested:.2f}, "
                       f"balance is Rs.{balance:.2f} and a minimum balance of "
                       f"Rs.{minimum_balance:.2f} must be kept "
                       f"(you can withdraw up to Rs.{allowed:.2f}).")
        super().__init__(message)
