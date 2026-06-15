import json
import os
from datetime import date
import csv
import requests
from typing import List, Dict, Any

class ExpenseTracker:
    def __init__(self, filename="expenses.json"):
        self.filename = filename
        self.expenses = []
        self.load_expenses()
    
    def load_expenses(self):
        """Load existing expenses from JSON file"""
        try:
            with open(self.filename, 'r') as file:
                self.expenses = json.load(file)
            print(f" Loaded {len(self.expenses)} existing expenses")
        except FileNotFoundError:
            # First run - no file exists yet
            print(" No existing data found. Starting fresh!")
            self.expenses = []
        except json.JSONDecodeError:
            # Bad JSON format
            print("  Error: expenses.json is corrupted. Starting fresh!")
            self.expenses = []
        except Exception as e:
            print(f"  Unexpected error loading file: {e}")
            self.expenses = []
    
    def save_expenses(self):
        """Save expenses to JSON file"""
        try:
            with open(self.filename, 'w') as file:
                json.dump(self.expenses, file, indent=2)
            return True
        except Exception as e:
            print(f" Error saving expenses: {e}")
            return False
    
    def add_expense(self, amount, category, description):
        """Add a new expense"""
        try:
            # Validate amount
            amount_float = float(amount)
            if amount_float <= 0:
                raise ValueError("Amount must be positive")
            
            # Generate new ID
            expense_id = max([e.get('id', 0) for e in self.expenses], default=0) + 1
            
            # Create expense entry
            expense = {
                'id': expense_id,
                'amount': amount_float,
                'category': str(category).lower().strip(),
                'description': str(description).strip(),
                'date': str(date.today())
            }
            
            # Validate required fields
            if not expense['category'] or not expense['description']:
                raise KeyError("Category and description cannot be empty")
            
            self.expenses.append(expense)
            
            if self.save_expenses():
                print(f" Expense #{expense_id} saved: {category} - {description} (${amount_float:.2f})")
                return expense_id
            else:
                return None
                
        except ValueError as e:
            print(f" Invalid amount: {e}")
            return None
        except KeyError as e:
            print(f" Missing field: {e}")
            return None
        except Exception as e:
            print(f" Unexpected error: {e}")
            return None
    
    def view_expenses(self):
        """List all expenses"""
        if not self.expenses:
            print("📭 No expenses recorded yet.")
            return
        
        print("\n" + "="*80)
        print(f"{'ID':<4} {'Date':<12} {'Category':<15} {'Amount':<10} {'Description':<30}")
        print("-"*80)
        
        for expense in self.expenses:
            try:
                print(f"{expense['id']:<4} {expense['date']:<12} {expense['category']:<15} "
                      f"${expense['amount']:<10.2f} {expense['description']:<30}")
            except KeyError as e:
                print(f"  Expense missing field: {e}")
        print("="*80)
    
    def total_by_category(self) -> Dict[str, float]:
        """Return dictionary of sums by category"""
        try:
            category_totals = {}
            for expense in self.expenses:
                category = expense.get('category', 'uncategorized')
                amount = expense.get('amount', 0)
                category_totals[category] = category_totals.get(category, 0) + amount
            
            print("\n Expenses by Category:")
            for category, total in category_totals.items():
                print(f"  • {category.capitalize()}: ${total:.2f}")
            
            return category_totals
            
        except Exception as e:
            print(f" Error calculating category totals: {e}")
            return {}
    
    def get_exchange_rate(self):
        """Fetch USD to PKR exchange rate (Bonus)"""
        try:
            response = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
            response.raise_for_status()
            data = response.json()
            pkr_rate = data['rates'].get('PKR', 0)
            return pkr_rate
        except requests.RequestException as e:
            print(f" Could not fetch exchange rate: {e}")
            return None
        except KeyError as e:
            print(f"  Unexpected API response format: {e}")
            return None
        except Exception as e:
            print(f"  Error fetching exchange rate: {e}")
            return None
    
    def monthly_summary(self):
        """Show total spent in current month with optional PKR conversion"""
        try:
            current_month = date.today().strftime("%Y-%m")
            monthly_total = 0
            
            for expense in self.expenses:
                expense_date = expense.get('date', '')
                if expense_date.startswith(current_month):
                    monthly_total += expense.get('amount', 0)
            
            print(f"\n Monthly Summary ({current_month}):")
            print(f"  • USD Total: ${monthly_total:.2f}")
            
            # Bonus: Fetch exchange rate and show PKR equivalent
            exchange_rate = self.get_exchange_rate()
            if exchange_rate:
                pkr_total = monthly_total * exchange_rate
                print(f"  • PKR Total: ₨{pkr_total:.2f} (Rate: 1 USD = {exchange_rate:.2f} PKR)")
            else:
                print("  • PKR conversion unavailable")
            
            return monthly_total
            
        except Exception as e:
            print(f" Error calculating monthly summary: {e}")
            return 0
    
    def export_csv(self):
        """Export expenses to CSV file"""
        try:
            csv_filename = "report.csv"
            with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['id', 'date', 'category', 'amount', 'description']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for expense in self.expenses:
                    writer.writerow(expense)
            
            print(f" Expenses exported to {csv_filename} successfully!")
            return True
            
        except Exception as e:
            print(f" Error exporting to CSV: {e}")
            return False


def main():
    """Main CLI interface"""
    tracker = ExpenseTracker()
    
    print("\n" + "="*50)
    print(" PERSONAL EXPENSE TRACKER ")
    print("="*50)
    
    while True:
        print("\n Options:")
        print("  1. Add Expense")
        print("  2. View All Expenses")
        print("  3. View Total by Category")
        print("  4. View Monthly Summary")
        print("  5. Export to CSV")
        print("  6. Exit")
        
        choice = input("\n Choose an option (1-6): ").strip()
        
        if choice == '1':
            print("\n ADD EXPENSE")
            try:
                amount = input("  Amount (USD): ")
                category = input("  Category (e.g., food, transport, shopping): ")
                description = input("  Description: ")
                tracker.add_expense(amount, category, description)
            except KeyboardInterrupt:
                print("\n Operation cancelled")
                
        elif choice == '2':
            print("\n ALL EXPENSES")
            tracker.view_expenses()
            
        elif choice == '3':
            print("\n CATEGORY SUMMARY")
            tracker.total_by_category()
            
        elif choice == '4':
            print("\n MONTHLY SUMMARY")
            tracker.monthly_summary()
            
        elif choice == '5':
            print("\n EXPORT TO CSV")
            tracker.export_csv()
            
        elif choice == '6':
            print("\n Goodbye! Have a great day!")
            break
            
        else:
            print(" Invalid option. Please choose 1-6")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n Program terminated by user. Goodbye!")
    except Exception as e:
        print(f"\n Fatal error: {e}")