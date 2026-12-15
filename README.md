# Python Banking System

[![CI](https://github.com/PHTMGatt/22-Banking-System/actions/workflows/ci.yml/badge.svg)](https://github.com/PHTMGatt/22-Banking-System/actions/workflows/ci.yml)

A command-line bank in plain Python: log in, then deposit, withdraw and transfer between checking and savings, with exact cents and an overdraft limit.

![Banking System CLI menu](docs/screenshot.png)

Solo coursework project by Bryen Gatt. It runs in a terminal, so there is no live site. Nothing is saved between runs and there is no real banking behind it.

## Run it

Needs Python 3 (CI runs 3.12). No packages to install.

```bash
git clone https://github.com/PHTMGatt/22-Banking-System.git
cd 22-Banking-System
python3 Main/main.py
```

On Windows, use `python` instead of `python3`.

Any email with an `@` and any password that meets the printed rules will log in, for example `demo@example.com` and `Demo#Pass1`. Never type a real password: it shows on the screen, and nothing needs one.

## What it does

- **Two accounts:** checking starts at $4,321.00 and savings at $6,543.21. Each may go up to $100 below zero, and no further.
- **Deposit, withdraw, transfer:** a transfer withdraws first, so a refused withdrawal never creates money on the other side.
- **Exact money:** balances are `Decimal`, not floats, so ten deposits of ten cents make exactly one dollar.
- **Bad input:** negative, zero, non-numeric and fraction-of-a-cent amounts are refused with a reason, and the program asks again.
- **Login checks:** the email and password are checked for *format* only, with three attempts. There are no stored users, so this is input validation practice, not authentication.

## Test it

```bash
python3 -m unittest discover -s Main/tests -t Main -v
```

The tests cover exact balances, refused amounts, the overdraft limit, the login rules and attempt limit, and full scripted sessions. GitHub Actions runs them on every push to `main` and on every pull request into it.

## How it is built

```
Main/
  main.py               login and menu loop
  BankingClasses/
    banking.py          abstract BankAccount base class
    checking.py         CheckingAccount
    savings.py          SavingsAccount
    money.py            exact amounts and the rules for a valid one
    validation.py       email and password format checks
  BankingFunctions/
    deposit.py          deposit prompts
    withdraw.py         withdrawal prompts
    transfer.py         transfer prompts and balance printout
  tests/test_banking.py
Develop/                an older copy, kept for comparison
```

`Develop/` still has the bugs the tests in `Main/` now guard against (float balances, and negative amounts that move money backwards). Run `Main/`.

## What I learned

- Giving two account types one interface with an abstract base class.
- Keeping the money rules in one place (`money.py`), so the prompts and the accounts cannot disagree about what a valid amount is.
- Why money should not be a float, and how a negative transfer can slip past an overdraft check.
