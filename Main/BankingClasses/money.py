# NOTE; Module docstring for the money helpers
"""Exact money handling: amounts are Decimal cents, never binary floats."""

# NOTE; Decimal keeps cents exact (0.70 + 0.10 == 0.80); float does not
from decimal import Decimal, InvalidOperation

# NOTE; One cent, the smallest amount the bank handles
CENT = Decimal("0.01")

# NOTE; Largest single deposit, withdrawal or transfer; keeps Decimal math exact
MAX_AMOUNT = Decimal("1000000000.00")


# NOTE; Convert a balance, limit or typed amount to an exact Decimal
def to_money(value):
    """
    Converts a number or numeric string to an exact Decimal.

    Floats go through str() first, so 0.1 becomes Decimal("0.1")
    instead of 0.1000000000000000055511151231257827.

    Raises:
        ValueError: If the value is not a finite number.
    """
    if isinstance(value, Decimal):
        money = value
    else:
        try:
            money = Decimal(str(value).strip())
        except InvalidOperation:
            # NOTE; Not a number at all (e.g. "abc")
            raise ValueError("Please enter a dollar amount.\n") from None
    # NOTE; Reject NaN and Infinity, which would corrupt the balance for good
    if not money.is_finite():
        raise ValueError("Please enter a dollar amount.\n")
    return money


# NOTE; Opening balances and limits must be real money too (negative is allowed: overdraft)
def to_cents(value):
    """
    Converts an opening balance or limit to an exact Decimal in whole cents.

    Raises:
        ValueError: If it is not a number, is too large or has fractions of a cent.
    """
    money = to_money(value)
    if abs(money) > MAX_AMOUNT or money != money.quantize(CENT):
        raise ValueError("Balances and limits must be whole cents.\n")
    return money


# NOTE; Validate an amount for a deposit, withdrawal or transfer
def parse_amount(value):
    """
    Validates a deposit, withdrawal or transfer amount.

    Returns:
        Decimal: The amount, if it is above zero, at most MAX_AMOUNT
        and in whole cents.

    Raises:
        ValueError: With a message for the user otherwise.
    """
    amount = to_money(value)
    # NOTE; Negative amounts would reverse the money flow and skip overdraft checks
    if amount <= 0:
        raise ValueError("Please enter an amount greater than zero.\n")
    if amount > MAX_AMOUNT:
        raise ValueError(f"Please enter an amount of ${MAX_AMOUNT:,.2f} or less.\n")
    # NOTE; Fractions of a cent are not real money
    if amount != amount.quantize(CENT):
        raise ValueError("Please enter whole cents (at most 2 decimal places).\n")
    return amount
