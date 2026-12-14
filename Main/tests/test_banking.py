"""
Regression tests for the banking CLI.

Run from the repo root (standard library only, no installs):
    python -m unittest discover -s Main/tests -t Main -v
"""

import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from decimal import Decimal
from unittest import mock

# NOTE; The app imports BankingClasses/BankingFunctions relative to Main/
MAIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if MAIN_DIR not in sys.path:
    sys.path.insert(0, MAIN_DIR)

from BankingClasses.checking import CheckingAccount  # noqa: E402
from BankingClasses.savings import SavingsAccount  # noqa: E402
from BankingClasses.validation import Validation  # noqa: E402
from BankingFunctions.deposit import handle_deposit  # noqa: E402
from BankingFunctions.transfer import handle_transfer  # noqa: E402
from BankingFunctions.withdraw import handle_withdrawal  # noqa: E402
from main import main  # noqa: E402

# NOTE; Format-valid demo login for the scripted session (not a real account)
DEMO_EMAIL = "tester@example.com"
DEMO_PASSWORD = "Demo#Pass1"


def run_with_input(func, answers, *args):
    """Calls func with scripted input() answers and returns what it printed."""
    out = io.StringIO()
    with mock.patch("builtins.input", side_effect=list(answers)), redirect_stdout(out):
        func(*args)
    return out.getvalue()


def demo_accounts():
    """The app's starting balances."""
    return CheckingAccount(4321.00), SavingsAccount(6543.21)


class ExactCentsTests(unittest.TestCase):
    """Balances must be exact to the cent (floats drift: 0.7 + 0.1 != 0.8)."""

    def test_cent_deposits_add_up_exactly(self):
        for account in (CheckingAccount(0, overdraft_limit=0), SavingsAccount(0, overdraft_limit=0)):
            with self.subTest(account=type(account).__name__):
                account.deposit(0.7)
                account.deposit(0.1)
                self.assertEqual(account.get_balance(), Decimal("0.80"))

    def test_can_withdraw_the_exact_balance(self):
        for account in (CheckingAccount(0, overdraft_limit=0), SavingsAccount(0, overdraft_limit=0)):
            with self.subTest(account=type(account).__name__):
                account.deposit(0.7)
                account.deposit(0.1)
                account.withdraw(0.8)  # float math said "Insufficient funds" here
                self.assertEqual(account.get_balance(), Decimal("0"))

    def test_typed_deposits_stay_exact(self):
        checking, savings = demo_accounts()
        for _ in range(3):
            run_with_input(handle_deposit, ["2", "0.10"], checking, savings)
        self.assertEqual(savings.get_balance(), Decimal("6543.51"))


class AmountValidationTests(unittest.TestCase):
    """Zero, negative, NaN, infinite and sub-cent amounts must be refused."""

    BAD_AMOUNTS = (-50, 0, float("nan"), float("inf"), "0.001")

    def test_accounts_refuse_bad_amounts(self):
        for bad in self.BAD_AMOUNTS:
            for account in (CheckingAccount(100), SavingsAccount(100)):
                with self.subTest(amount=bad, account=type(account).__name__):
                    with self.assertRaises(ValueError):
                        account.deposit(bad)
                    with self.assertRaises(ValueError):
                        account.withdraw(bad)
                    self.assertEqual(account.get_balance(), Decimal("100"))

    def test_negative_transfer_cannot_drain_savings(self):
        # NOTE; Old code: checking gained $10,000 and savings went to -$3,456.79,
        # NOTE; far past the $100 overdraft limit
        checking, savings = demo_accounts()
        out = run_with_input(handle_transfer, ["1", "-10000", "q"], checking, savings)
        self.assertEqual(checking.get_balance(), Decimal("4321.00"))
        self.assertEqual(savings.get_balance(), Decimal("6543.21"))
        self.assertIn("greater than zero", out)

    def test_negative_deposit_cannot_bypass_overdraft(self):
        checking, savings = demo_accounts()
        run_with_input(handle_deposit, ["1", "-5000", "q"], checking, savings)
        self.assertEqual(checking.get_balance(), Decimal("4321.00"))

    def test_negative_withdrawal_cannot_create_money(self):
        checking, savings = demo_accounts()
        run_with_input(handle_withdrawal, ["2", "-5000", "q"], checking, savings)
        self.assertEqual(savings.get_balance(), Decimal("6543.21"))

    def test_inf_and_nan_do_not_corrupt_balance(self):
        for word in ("inf", "nan", "Infinity"):
            with self.subTest(word=word):
                checking, savings = demo_accounts()
                run_with_input(handle_deposit, ["2", word, "q"], checking, savings)
                self.assertEqual(savings.get_balance(), Decimal("6543.21"))

    def test_sub_cent_amount_refused(self):
        checking, savings = demo_accounts()
        run_with_input(handle_deposit, ["1", "10.005", "q"], checking, savings)
        self.assertEqual(checking.get_balance(), Decimal("4321.00"))

    def test_valid_transfer_still_works(self):
        checking, savings = demo_accounts()
        out = run_with_input(handle_transfer, ["2", "1000.21"], checking, savings)
        self.assertEqual(checking.get_balance(), Decimal("5321.21"))
        self.assertEqual(savings.get_balance(), Decimal("5543.00"))
        self.assertIn("Checking: $5,321.21", out)

    def test_overdraft_limit_still_enforced(self):
        checking, savings = demo_accounts()
        out = run_with_input(handle_withdrawal, ["1", "4421.01", "q"], checking, savings)
        self.assertIn("Insufficient funds", out)
        self.assertEqual(checking.get_balance(), Decimal("4321.00"))
        run_with_input(handle_withdrawal, ["1", "4421.00"], checking, savings)
        self.assertEqual(checking.get_balance(), Decimal("-100.00"))


class OpeningValueTests(unittest.TestCase):
    def test_sub_cent_opening_balances_and_limits_are_refused(self):
        for account in (CheckingAccount, SavingsAccount):
            for balance, limit in (("0.001", "100"), ("0", "0.007"), ("1e40", "100")):
                with self.subTest(account=account.__name__, balance=balance, limit=limit):
                    with self.assertRaises(ValueError):
                        account(balance, limit)
            self.assertEqual(account("-5.10", "100.00").get_balance(), Decimal("-5.10"))


class RetryTests(unittest.TestCase):
    """Re-prompting must loop, not recurse (old code hit RecursionError)."""

    def test_many_bad_amounts_do_not_crash(self):
        checking, savings = demo_accounts()
        answers = ["1", "abc"] * 1200 + ["q"]
        for handler in (handle_deposit, handle_withdrawal, handle_transfer):
            with self.subTest(handler=handler.__name__):
                run_with_input(handler, answers, checking, savings)

    def test_many_bad_menu_choices_do_not_crash(self):
        checking, savings = demo_accounts()
        run_with_input(handle_deposit, ["x"] * 1200 + ["q"], checking, savings)


class LoginTests(unittest.TestCase):
    """The login format checks and the three-attempt limit."""

    def test_password_needs_every_character_type(self):
        self.assertTrue(Validation.validate_password(DEMO_PASSWORD))
        for bad in ("Aa1!aaa", "lower#case1", "UPPER#CASE1", "NoDigits#x", "NoSpecial1"):
            with self.subTest(bad):
                self.assertFalse(Validation.validate_password(bad))

    def test_email_needs_an_at_sign(self):
        self.assertTrue(Validation.validate_email(DEMO_EMAIL))
        self.assertFalse(Validation.validate_email("tester.example.com"))

    def test_third_attempt_can_still_log_in(self):
        answers = ["bad", "bad", "bad", "bad", DEMO_EMAIL, DEMO_PASSWORD, "q"]
        self.assertIn("Here are your account balances", run_with_input(main, answers))

    def test_three_bad_logins_end_the_program(self):
        printed = run_with_input(main, ["bad"] * 6)
        self.assertIn("Maximum number of attempts reached", printed)
        self.assertNotIn("balances", printed)


class CleanExitTests(unittest.TestCase):
    """Closed input (Ctrl+D / Ctrl+Z, piped input running out) must not dump a traceback."""

    def run_app(self, stdin_text):
        return subprocess.run(
            [sys.executable, "main.py"],
            cwd=MAIN_DIR,
            input=stdin_text,
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def test_closed_input_at_login(self):
        result = self.run_app("")
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.returncode, 0)

    def test_closed_input_mid_session(self):
        result = self.run_app(f"{DEMO_EMAIL}\n{DEMO_PASSWORD}\n1\n")
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.returncode, 0)

    def test_full_session_runs(self):
        result = self.run_app(f"{DEMO_EMAIL}\n{DEMO_PASSWORD}\n1\n1\n0.10\n4\nq\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Checking: $4,321.10", result.stdout)


if __name__ == "__main__":
    unittest.main()
