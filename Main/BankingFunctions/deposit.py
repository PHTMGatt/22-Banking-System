# NOTE; Module docstring for deposit handler
"""This function handles the deposit process for the user."""

# NOTE; Exact Decimal amount parsing and validation
from BankingClasses.money import parse_amount

# NOTE; Define function to handle deposits into checking or savings
def handle_deposit(checking, savings):
    """
    This function handles the deposit process for the user.

    Parameters:
    checking (Account): The checking account object.
    savings (Account): The savings account object.
    """
    # NOTE; Re-prompt in a loop (recursion crashed after ~1000 bad entries)
    while True:
        # NOTE; Prompt user to choose account or quit
        print("Which account would you like to make a deposit?")
        account_choice = input(
            "Enter 1 for checking,\n"
            "enter 2 for savings,\n"
            "enter q to quit: "
        )
        # NOTE; Exit early if user opts to quit
        if account_choice == 'q':
            return

        # NOTE; Validate selection is either checking or savings
        if account_choice not in ['1', '2']:
            print("Invalid choice. Please enter 1, 2, or q.\n")
            continue

        try:
            # NOTE; Prompt for deposit amount: exact cents, above zero
            amount = parse_amount(input("How much would you like to deposit? "))
        except ValueError as e:
            # NOTE; Show what was wrong with the amount and retry
            print(e)
            continue

        # NOTE; Perform deposit on the selected account
        if account_choice == '1':
            checking.deposit(amount)  # NOTE; Deposit into checking
            print(f"Here is your checking balance: ${checking.get_balance():,.2f}")
        else:
            savings.deposit(amount)   # NOTE; Deposit into savings
            print(f"Here is your savings balance: ${savings.get_balance():,.2f}")
        return
