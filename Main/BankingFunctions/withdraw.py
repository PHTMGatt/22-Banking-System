# NOTE; Module docstring for withdrawal handler
"""This function handles the withdrawal process for the user."""

# NOTE; Exact Decimal amount parsing and validation
from BankingClasses.money import parse_amount

# NOTE; Define function to handle withdrawals from checking or savings
def handle_withdrawal(checking, savings):
    """
    Handles the withdrawal of funds for checking and savings accounts.

    Parameters:
    - checking (CheckingAccount): The checking account object.
    - savings (SavingsAccount): The savings account object.
    """
    # NOTE; Re-prompt in a loop (recursion crashed after ~1000 bad entries)
    while True:
        # NOTE; Prompt user to choose account or quit
        print("Which account would you like to make a withdrawal?")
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
            # NOTE; Prompt for withdrawal amount: exact cents, above zero
            amount = parse_amount(input("How much would you like to withdraw? "))

            # NOTE; Perform withdrawal on selected account and show updated balance
            if account_choice == '1':
                checking.withdraw(amount)  # NOTE; Withdraw from checking
                print(f"Here is your checking balance: ${checking.get_balance():,.2f}")
            else:
                savings.withdraw(amount)   # NOTE; Withdraw from savings
                print(f"Here is your savings balance: ${savings.get_balance():,.2f}")
            return
        except ValueError as e:
            # NOTE; Bad amount or overdraft limit reached: show why and retry
            print(e)
