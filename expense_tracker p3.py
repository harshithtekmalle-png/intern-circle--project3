"""Personal Expense Tracker that stores data in a CSV file."""

import csv
import math
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path

FILE = Path(__file__).with_name("expenses.csv")
FIELDS = ["date", "category", "description", "amount"]
CATEGORIES = ["Food", "Travel", "Study", "Bills", "Fun"]


# Create the file with a header row if it is missing or empty.
def ensure_file():
    if not FILE.exists() or FILE.stat().st_size == 0:
        with open(FILE, "w", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, FIELDS).writeheader()


# Read all expenses, skipping rows that were damaged by hand editing.
def load_expenses():
    ensure_file()
    rows = []
    with open(FILE, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            try:
                datetime.strptime(row["date"], "%Y-%m-%d")
                row["amount"] = float(row["amount"])
                if not math.isfinite(row["amount"]) or not row["category"]:
                    raise ValueError
            except (ValueError, TypeError, KeyError):
                print("Skipped a damaged row:", row)
                continue
            rows.append(row)
    return rows


# Add one expense to the end of the file.
def save_expense(row):
    ensure_file()
    with open(FILE, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, FIELDS).writerow(row)


# Ask for a date; Enter means today.
def read_date():
    while True:
        text = input("Date YYYY-MM-DD (Enter for today): ").strip()
        if not text:
            return date.today().isoformat()
        try:
            return datetime.strptime(text, "%Y-%m-%d").date().isoformat()
        except ValueError:
            print("Invalid date. Example: 2026-12-23")


# Ask the user to pick one category by number.
def read_category():
    for number, name in enumerate(CATEGORIES, 1):
        print(f"  {number}) {name}")
    while True:
        choice = input("Category number: ").strip()
        if choice in [str(n) for n in range(1, len(CATEGORIES) + 1)]:
            return CATEGORIES[int(choice) - 1]
        print("Please pick a number from the list.")


# Ask for an amount greater than zero.
def read_amount():
    while True:
        try:
            amount = round(float(input("Amount: ")), 2)
        except ValueError:
            print("Please enter a number, for example 120.50")
            continue
        if math.isfinite(amount) and amount > 0:
            return amount
        print("The amount must be more than zero.")


def add_expense():
    row = {"date": read_date(), "category": read_category(),
           "description": input("Description: ").strip(),
           "amount": f"{read_amount():.2f}"}
    save_expense(row)
    print("Saved.")


# Print expenses as a table with a total.
def show_table(rows):
    if not rows:
        print("No expenses found.")
        return
    print(f"\n{'Date':<12}{'Category':<10}{'Description':<26}{'Amount':>10}")
    for row in sorted(rows, key=lambda r: r["date"]):
        print(f"{row['date']:<12}{row['category']:<10}"
              f"{(row['description'] or '')[:24]:<26}{row['amount']:>10.2f}")
    print(f"{'Total':<48}{sum(r['amount'] for r in rows):>10.2f}")


def filter_expenses():
    choice = input("Filter by 1) category  2) month: ").strip()
    if choice == "1":
        wanted = read_category()
        show_table([r for r in load_expenses() if r["category"] == wanted])
    elif choice == "2":
        month = input("Month YYYY-MM: ").strip()
        try:
            month = datetime.strptime(month, "%Y-%m").strftime("%Y-%m")
        except ValueError:
            print("Invalid month. Example: 2026-12")
            return
        show_table([r for r in load_expenses() if r["date"][:7] == month])
    else:
        print("Please choose 1 or 2.")


def show_summary():
    rows = load_expenses()
    if not rows:
        print("No expenses found.")
        return
    totals = defaultdict(float)
    for row in rows:
        totals[row["category"]] += row["amount"]
    print()
    for name, total in sorted(totals.items(), key=lambda t: t[1], reverse=True):
        print(f"{name:<12}{total:>10.2f}")
    print(f"{'Grand total':<12}{sum(totals.values()):>10.2f}")
    big = max(rows, key=lambda r: r["amount"])
    print(f"Biggest: {big['amount']:.2f} ({big['description']}, {big['date']})")


def main():
    ensure_file()
    actions = {"1": add_expense, "2": lambda: show_table(load_expenses()),
               "3": filter_expenses, "4": show_summary}
    while True:
        print("\n1) Add  2) View all  3) Filter  4) Summary  5) Quit")
        choice = input("Choose: ").strip()
        if choice == "5":
            break
        if choice in actions:
            actions[choice]()
        else:
            print("Please choose 1 to 5.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
