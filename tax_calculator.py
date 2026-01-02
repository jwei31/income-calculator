import argparse
import json

PAY_PERIODS_PER_YEAR = 26
TAX_BRACKETS_FILE = "tax_brackets.json"
SAVINGS_FILE = "savings.json"
EXPENSES_FILE = "expenses.json"
SOCIAL_SECURITY_RATE = 0.062
MEDICARE_RATE = 0.0145
SDI_RATE = 0.01

# income is annual
def calc_tax(income, brackets):
    tax = 0.0
    prev_limit = 0.0

    for limit, rate in brackets:
        if limit is None:
            # Top bracket
            taxable_amount = income - prev_limit
            if taxable_amount > 0:
                tax += taxable_amount * rate
            break

        if income > limit:
            taxable_amount = limit - prev_limit
            tax += taxable_amount * rate
            prev_limit = limit
        else:
            taxable_amount = income - prev_limit
            if taxable_amount > 0:
                tax += taxable_amount * rate
            break

    return tax

if __name__ == "__main__":
    # parse arguments
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--income",
        required=True, 
        type=float, 
        help="Annual gross income"
    )
    parser.add_argument(
        "--deduction",
        type=float,
        default=0.0,
        help="401k deduction rate as a proportion (e.g. 0.1 for 10%)"
    )
    parser.add_argument(
        "--brackets",
        default="brackets.json",
        help="JSON file containing tax brackets"
    )
    args = parser.parse_args()

    print(f"Annual income: {args.income}")

    # deductions
    annual_401k = args.income * args.deduction
    taxable_income = args.income - annual_401k
    print(f"Taxable income: {taxable_income}")

    # load bracket JSON
    with open(TAX_BRACKETS_FILE, "r") as f:
        data = json.load(f)

    # compute tax
    total_tax = 0.0
    print("Tax calculation")
    for name, brackets in data.items():
        tax = calc_tax(taxable_income, brackets)
        tax = round(tax, 2)
        print(f"- {name}: {tax}")
        total_tax += tax
    print(f"Total tax deducted: {total_tax}")

    # compute take-home pay
    post_tax_income = (taxable_income - total_tax) / PAY_PERIODS_PER_YEAR
    post_tax_income = round(post_tax_income, 2)
    print(f"Post-tax income per pay period: {post_tax_income}")

    # compute savings
    print("Money allocated to savings")
    with open(SAVINGS_FILE, "r") as f:
        savings = json.load(f)
    total_savings = 0.0
    for saving_type, amount in savings.items():
        print(f"- {saving_type}: {amount}")
        total_savings += amount
    print(f"Total amount allocated for savings: {total_savings}")

    # disposable income
    disposable_income = round(post_tax_income - total_savings, 2)
    print(f"Disposable income: {disposable_income}")

    # display expenses
    total_min_expense, total_max_expense = 0.0, 0.0
    with open(EXPENSES_FILE, "r") as f:
        expenses = json.load(f)
    print("Calculating expenses")
    for name, amounts in expenses.items():
        min_amount, max_amount = amounts
        print(f"- {name}: {min_amount}-{max_amount}")
        total_min_expense += min_amount
        total_max_expense += max_amount
    print(f"Expenses range: {total_min_expense}-{total_max_expense}")