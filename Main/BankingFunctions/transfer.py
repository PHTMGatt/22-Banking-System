# NOTE; Module docstring for transfer handler and balance display
""" This module handles fund transfers and displays account balances for the user. """

# NOTE; Exact Decimal amount parsing and validation
from BankingClasses.money import parse_amount

# NOTE; Define function to transfer funds between checking and savings
def handle_transfer(checking, savings):
    """
    Handles the transfer of funds between checking and savings accounts.

    Parameters:
    - checking (Account): The checking account object.
    - savings (Account): The savings account object.
    """
    # NOTE; Re-prompt in a loop (recursion crashed after ~1000 bad entries)
    while True:
        # NOTE; Prompt user to choose source account or quit
        print("Which account would you like to transfer from?")
        account_choice = input(
            "Enter 1 to transfer from checking to savings,\n"
            "enter 2 to transfer from savings to checking,\n"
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
            # NOTE; Prompt for transfer amount: exact cents, above zero
            # NOTE; (a negative amount used to move money backwards and skip the overdraft check)
            amount = parse_amount(input("How much would you like to transfer? "))

            # NOTE; Withdraw from source first; it raises before anything moves if funds are short
            if account_choice == '1':
                checking.withdraw(amount)  # NOTE; Withdraw from checking
                savings.deposit(amount)    # NOTE; Deposit into savings
            else:
                savings.withdraw(amount)   # NOTE; Withdraw from savings
                checking.deposit(amount)   # NOTE; Deposit into checking
        except ValueError as e:
            # NOTE; Bad amount or overdraft limit reached: show why and retry
            print(e)
            continue

        # NOTE; Display updated balances after transfer
        balances(checking, savings)
        return

# NOTE; Helper function to print both account balances
def balances(checking, savings):
    """This function prints the account balances for the user."""
    # NOTE; Header for balance display
    print("\nHere are your account balances:")
    # NOTE; Show checking balance formatted with commas and two decimals
    print(f"Checking: ${checking.get_balance():,.2f}")
    # NOTE; Show savings balance formatted with commas and two decimals
    print(f"Savings:  ${savings.get_balance():,.2f}")
