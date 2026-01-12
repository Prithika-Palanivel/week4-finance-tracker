import json
import os
from datetime import datetime
from collections import defaultdict

DATA_FILE = "expenses.json"
BACKUP_FILE = "expenses_backup.json"


# -------------------- EXPENSE CLASS --------------------
class Expense:
    def __init__(self, date, amount, category, description):
        self.date = self.validate_date(date)
        self.amount = self.validate_amount(amount)
        self.category = category.strip()
        self.description = description.strip()

    def validate_date(self, date):
        try:
            datetime.strptime(date, "%Y-%m-%d")
            return date
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")

    def validate_amount(self, amount):
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Amount must be greater than 0")
        return amount

    def to_dict(self):
        return {
            "date": self.date,
            "amount": self.amount,
            "category": self.category,
            "description": self.description
        }


# -------------------- EXPENSE MANAGER --------------------
class ExpenseManager:
    def __init__(self):
        self.expenses = []

    def add_expense(self, expense):
        self.expenses.append(expense)

    def list_expenses(self):
        return self.expenses

    def search_by_category(self, category):
        return [e for e in self.expenses if e.category.lower() == category.lower()]


# -------------------- FILE HANDLER --------------------
def save_expenses(expenses):
    try:
        with open(DATA_FILE, "w") as file:
            json.dump([e.to_dict() for e in expenses], file, indent=4)
    except IOError:
        print("❌ Error saving data!")


def load_expenses():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
            return [Expense(**item) for item in data]
    except json.JSONDecodeError:
        print("⚠️ File corrupted. Restoring backup...")
        restore_backup()
        return []


def backup_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as src, open(BACKUP_FILE, "w") as dst:
            dst.write(src.read())


def restore_backup():
    if os.path.exists(BACKUP_FILE):
        with open(BACKUP_FILE, "r") as src, open(DATA_FILE, "w") as dst:
            dst.write(src.read())


# -------------------- REPORTS --------------------
def monthly_report(expenses, month):
    total = 0
    for e in expenses:
        if e.date.startswith(month):
            total += e.amount
    return total


def category_breakdown(expenses):
    breakdown = defaultdict(float)
    for e in expenses:
        breakdown[e.category] += e.amount
    return breakdown


# -------------------- MAIN APPLICATION --------------------
class FinanceTracker:
    def __init__(self):
        self.manager = ExpenseManager()
        self.manager.expenses = load_expenses()

    def run(self):
        print("=" * 60)
        print("          PERSONAL FINANCE TRACKER")
        print("=" * 60)

        while True:
            print("\n1. Add Expense")
            print("2. View Expenses")
            print("3. Search by Category")
            print("4. Monthly Report")
            print("5. Category Breakdown")
            print("6. Backup Data")
            print("0. Exit")

            choice = input("Enter choice: ")

            if choice == "1":
                self.add_expense()
            elif choice == "2":
                self.view_expenses()
            elif choice == "3":
                self.search_expense()
            elif choice == "4":
                self.monthly_summary()
            elif choice == "5":
                self.show_breakdown()
            elif choice == "6":
                backup_data()
                print("✅ Backup created successfully")
            elif choice == "0":
                save_expenses(self.manager.expenses)
                print("👋 Exiting... Data saved.")
                break
            else:
                print("❌ Invalid choice")

    def add_expense(self):
        try:
            date = input("Date (YYYY-MM-DD): ")
            amount = input("Amount: ")
            category = input("Category: ")
            description = input("Description: ")

            expense = Expense(date, amount, category, description)
            self.manager.add_expense(expense)
            save_expenses(self.manager.expenses)
            print("✅ Expense added successfully")

        except ValueError as e:
            print("❌", e)

    def view_expenses(self):
        expenses = self.manager.list_expenses()
        if not expenses:
            print("No expenses found.")
            return

        for i, e in enumerate(expenses, 1):
            print(f"{i}. {e.date} | ₹{e.amount} | {e.category} | {e.description}")

    def search_expense(self):
        category = input("Enter category to search: ")
        results = self.manager.search_by_category(category)

        if not results:
            print("No matching expenses found.")
            return

        for e in results:
            print(f"{e.date} | ₹{e.amount} | {e.category} | {e.description}")

    def monthly_summary(self):
        month = input("Enter month (YYYY-MM): ")
        total = monthly_report(self.manager.expenses, month)
        print(f"📊 Total expenses for {month}: ₹{total}")

    def show_breakdown(self):
        breakdown = category_breakdown(self.manager.expenses)
        for category, amount in breakdown.items():
            print(f"{category}: ₹{amount}")


# -------------------- RUN PROGRAM --------------------
if __name__ == "__main__":
    app = FinanceTracker()
    app.run()
