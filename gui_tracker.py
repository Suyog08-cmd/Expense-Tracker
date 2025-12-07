import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
from datetime import datetime, timedelta
import statistics
from collections import defaultdict
import csv

class ExpenseTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ExpenseWise - Smart Expense Tracker")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize data
        self.filename = 'expenses.json'
        self.expenses = self.load_expenses()
        self.budgets = self.load_budgets()
        
        # Create GUI
        self.create_widgets()
        self.refresh_expense_list()
        self.update_dashboard()
        
    def load_expenses(self):
        if os.path.exists(self.filename):
            with open(self.filename, 'r') as f:
                return json.load(f)
        return []
    
    def save_expenses(self):
        with open(self.filename, 'w') as f:
            json.dump(self.expenses, f, indent=2)
    
    def load_budgets(self):
        budget_file = 'budgets.json'
        if os.path.exists(budget_file):
            with open(budget_file, 'r') as f:
                return json.load(f)
        return {'total': 2000, 'categories': {}}
    
    def save_budgets(self):
        with open('budgets.json', 'w') as f:
            json.dump(self.budgets, f, indent=2)
    
    def create_widgets(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Left panel - Dashboard
        self.create_dashboard(main_frame)
        
        # Right panel - Expenses
        self.create_expenses_panel(main_frame)
        
        # Bottom panel - Add expense form
        self.create_add_expense_form(main_frame)
    
    def create_dashboard(self, parent):
        dashboard_frame = ttk.LabelFrame(parent, text="Dashboard", padding="10")
        dashboard_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5))
        
        # Stats cards
        self.total_label = ttk.Label(dashboard_frame, text="Total Expenses: $0.00", font=('Arial', 12, 'bold'))
        self.total_label.grid(row=0, column=0, sticky=tk.W, pady=5)
        
        self.month_label = ttk.Label(dashboard_frame, text="This Month: $0.00", font=('Arial', 10))
        self.month_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.daily_label = ttk.Label(dashboard_frame, text="Daily Average: $0.00", font=('Arial', 10))
        self.daily_label.grid(row=2, column=0, sticky=tk.W, pady=5)
        
        # Budget status
        ttk.Separator(dashboard_frame, orient='horizontal').grid(row=3, column=0, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(dashboard_frame, text="Budget Status", font=('Arial', 11, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=5)
        
        self.budget_progress = ttk.Progressbar(dashboard_frame, length=200, mode='determinate')
        self.budget_progress.grid(row=5, column=0, sticky=(tk.W, tk.E), pady=5)
        
        self.budget_label = ttk.Label(dashboard_frame, text="$0.00 / $2000.00 (0%)")
        self.budget_label.grid(row=6, column=0, sticky=tk.W, pady=5)
        
        # Category breakdown
        ttk.Separator(dashboard_frame, orient='horizontal').grid(row=7, column=0, sticky=(tk.W, tk.E), pady=10)
        
        ttk.Label(dashboard_frame, text="Categories", font=('Arial', 11, 'bold')).grid(row=8, column=0, sticky=tk.W, pady=5)
        
        # Category listbox
        self.category_listbox = tk.Listbox(dashboard_frame, height=8, width=30)
        self.category_listbox.grid(row=9, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Action buttons
        ttk.Separator(dashboard_frame, orient='horizontal').grid(row=10, column=0, sticky=(tk.W, tk.E), pady=10)
        
        button_frame = ttk.Frame(dashboard_frame)
        button_frame.grid(row=11, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(button_frame, text="Set Budget", command=self.set_budget).grid(row=0, column=0, padx=2)
        ttk.Button(button_frame, text="Export CSV", command=self.export_csv).grid(row=0, column=1, padx=2)
        ttk.Button(button_frame, text="Refresh", command=self.refresh_all).grid(row=0, column=2, padx=2)
    
    def create_expenses_panel(self, parent):
        expenses_frame = ttk.LabelFrame(parent, text="Recent Expenses", padding="10")
        expenses_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0))
        
        # Search and filter
        search_frame = ttk.Frame(expenses_frame)
        search_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").grid(row=0, column=0, padx=5)
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        self.search_entry.grid(row=0, column=1, padx=5)
        self.search_entry.bind('<KeyRelease>', self.filter_expenses)
        
        ttk.Label(search_frame, text="Category:").grid(row=0, column=2, padx=5)
        self.category_filter = ttk.Combobox(search_frame, values=["All", "food", "transport", "shopping", "entertainment", "bills", "healthcare", "other"], width=15)
        self.category_filter.grid(row=0, column=3, padx=5)
        self.category_filter.set("All")
        self.category_filter.bind('<<ComboboxSelected>>', self.filter_expenses)
        
        # Expenses treeview
        columns = ('Date', 'Description', 'Category', 'Amount')
        self.expenses_tree = ttk.Treeview(expenses_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.expenses_tree.heading(col, text=col)
            self.expenses_tree.column(col, width=120)
        
        self.expenses_tree.column('Description', width=200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(expenses_frame, orient=tk.VERTICAL, command=self.expenses_tree.yview)
        self.expenses_tree.configure(yscrollcommand=scrollbar.set)
        
        self.expenses_tree.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
        
        # Right-click menu
        self.expenses_tree.bind('<Button-3>', self.show_context_menu)
        
        # Configure grid weights
        expenses_frame.columnconfigure(0, weight=1)
        expenses_frame.rowconfigure(1, weight=1)
    
    def create_add_expense_form(self, parent):
        form_frame = ttk.LabelFrame(parent, text="Add New Expense", padding="10")
        form_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # Form fields
        fields = [
            ("Amount:", "amount_entry", 0),
            ("Category:", "category_combo", 1),
            ("Description:", "description_entry", 2),
            ("Date:", "date_entry", 3)
        ]
        
        self.form_vars = {}
        
        for label_text, attr_name, row in fields:
            ttk.Label(form_frame, text=label_text).grid(row=row, column=0, sticky=tk.W, padx=5, pady=2)
            
            if attr_name == "category_combo":
                combo = ttk.Combobox(form_frame, values=["food", "transport", "shopping", "entertainment", "bills", "healthcare", "other"], width=30)
                combo.grid(row=row, column=1, sticky=(tk.W, tk.E), padx=5, pady=2)
                self.form_vars[attr_name] = combo
            else:
                entry = ttk.Entry(form_frame, width=32)
                entry.grid(row=row, column=1, sticky=(tk.W, tk.E), padx=5, pady=2)
                self.form_vars[attr_name] = entry
        
        # Set default date to today
        self.form_vars["date_entry"].insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        # Buttons
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Add Expense", command=self.add_expense).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="AI Categorize", command=self.ai_categorize_form).grid(row=0, column=1, padx=5)
        ttk.Button(button_frame, text="Clear Form", command=self.clear_form).grid(row=0, column=2, padx=5)
        
        # Configure grid weights
        form_frame.columnconfigure(1, weight=1)
    
    def add_expense(self):
        try:
            amount = float(self.form_vars["amount_entry"].get())
            category = self.form_vars["category_combo"].get()
            description = self.form_vars["description_entry"].get()
            date = self.form_vars["date_entry"].get()
            
            if not all([amount, category, description, date]):
                messagebox.showerror("Error", "Please fill all fields")
                return
            
            expense = {
                'id': len(self.expenses) + 1,
                'amount': amount,
                'category': category,
                'description': description,
                'date': date,
                'timestamp': datetime.now().isoformat()
            }
            
            self.expenses.append(expense)
            self.save_expenses()
            
            self.refresh_expense_list()
            self.update_dashboard()
            self.clear_form()
            
            messagebox.showinfo("Success", f"Added expense: ${amount:.2f} for {description}")
            
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
    
    def ai_categorize(self, description):
        keywords = {
            'food': ['restaurant', 'food', 'grocery', 'coffee', 'meal', 'pizza', 'burger'],
            'transport': ['gas', 'uber', 'taxi', 'bus', 'train', 'metro', 'parking'],
            'shopping': ['amazon', 'walmart', 'store', 'clothes', 'shoes', 'electronics'],
            'entertainment': ['movie', 'netflix', 'spotify', 'game', 'concert'],
            'bills': ['electric', 'water', 'internet', 'phone', 'rent', 'mortgage'],
            'healthcare': ['doctor', 'pharmacy', 'medicine', 'hospital', 'dental']
        }
        
        description_lower = description.lower()
        for category, words in keywords.items():
            if any(word in description_lower for word in words):
                return category
        return 'other'
    
    def ai_categorize_form(self):
        description = self.form_vars["description_entry"].get()
        if not description:
            messagebox.showwarning("Warning", "Please enter a description first")
            return
        
        suggested_category = self.ai_categorize(description)
        self.form_vars["category_combo"].set(suggested_category)
        
        result = messagebox.askyesno("AI Suggestion", f"AI suggests category: {suggested_category}\n\nUse this category?")
        if not result:
            self.form_vars["category_combo"].set("")
    
    def clear_form(self):
        self.form_vars["amount_entry"].delete(0, tk.END)
        self.form_vars["category_combo"].set("")
        self.form_vars["description_entry"].delete(0, tk.END)
        self.form_vars["date_entry"].delete(0, tk.END)
        self.form_vars["date_entry"].insert(0, datetime.now().strftime('%Y-%m-%d'))
    
    def refresh_expense_list(self):
        # Clear existing items
        for item in self.expenses_tree.get_children():
            self.expenses_tree.delete(item)
        
        # Add expenses
        for expense in sorted(self.expenses, key=lambda x: x['date'], reverse=True):
            self.expenses_tree.insert('', tk.END, values=(
                expense['date'],
                expense['description'],
                expense['category'],
                f"${expense['amount']:.2f}"
            ), tags=(str(expense['id']),))
    
    def filter_expenses(self, event=None):
        search_term = self.search_var.get().lower()
        category_filter = self.category_filter.get()
        
        # Clear existing items
        for item in self.expenses_tree.get_children():
            self.expenses_tree.delete(item)
        
        # Filter and add expenses
        filtered_expenses = self.expenses
        
        if category_filter != "All":
            filtered_expenses = [exp for exp in filtered_expenses if exp['category'] == category_filter]
        
        if search_term:
            filtered_expenses = [exp for exp in filtered_expenses 
                               if search_term in exp['description'].lower() or 
                                  search_term in exp['category'].lower()]
        
        for expense in sorted(filtered_expenses, key=lambda x: x['date'], reverse=True):
            self.expenses_tree.insert('', tk.END, values=(
                expense['date'],
                expense['description'],
                expense['category'],
                f"${expense['amount']:.2f}"
            ), tags=(str(expense['id']),))
    
    def update_dashboard(self):
        # Calculate stats
        total = sum(exp['amount'] for exp in self.expenses)
        current_month = datetime.now().strftime('%Y-%m')
        month_total = sum(exp['amount'] for exp in self.expenses if exp['date'].startswith(current_month))
        
        if self.expenses:
            dates = set(exp['date'] for exp in self.expenses)
            daily_avg = total / len(dates)
        else:
            daily_avg = 0
        
        # Update labels
        self.total_label.config(text=f"Total Expenses: ${total:.2f}")
        self.month_label.config(text=f"This Month: ${month_total:.2f}")
        self.daily_label.config(text=f"Daily Average: ${daily_avg:.2f}")
        
        # Update budget progress
        budget_total = self.budgets['total']
        budget_percentage = (month_total / budget_total * 100) if budget_total > 0 else 0
        self.budget_progress['value'] = min(budget_percentage, 100)
        self.budget_label.config(text=f"${month_total:.2f} / ${budget_total:.2f} ({budget_percentage:.1f}%)")
        
        # Update categories
        self.category_listbox.delete(0, tk.END)
        categories = defaultdict(float)
        for expense in self.expenses:
            categories[expense['category']] += expense['amount']
        
        for category, amount in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            percentage = (amount / total * 100) if total > 0 else 0
            self.category_listbox.insert(tk.END, f"{category.title()}: ${amount:.2f} ({percentage:.1f}%)")
    
    def show_context_menu(self, event):
        item = self.expenses_tree.selection()[0]
        expense_id = self.expenses_tree.item(item)['tags'][0]
        
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="Delete", command=lambda: self.delete_expense(int(expense_id)))
        menu.add_command(label="Edit", command=lambda: self.edit_expense(int(expense_id)))
        menu.post(event.x_root, event.y_root)
    
    def delete_expense(self, expense_id):
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this expense?"):
            self.expenses = [exp for exp in self.expenses if exp['id'] != expense_id]
            self.save_expenses()
            self.refresh_expense_list()
            self.update_dashboard()
    
    def edit_expense(self, expense_id):
        expense = next((exp for exp in self.expenses if exp['id'] == expense_id), None)
        if expense:
            self.form_vars["amount_entry"].delete(0, tk.END)
            self.form_vars["amount_entry"].insert(0, str(expense['amount']))
            self.form_vars["category_combo"].set(expense['category'])
            self.form_vars["description_entry"].delete(0, tk.END)
            self.form_vars["description_entry"].insert(0, expense['description'])
            self.form_vars["date_entry"].delete(0, tk.END)
            self.form_vars["date_entry"].insert(0, expense['date'])
            
            # Delete the old expense
            self.expenses = [exp for exp in self.expenses if exp['id'] != expense_id]
            self.save_expenses()
            self.refresh_expense_list()
            self.update_dashboard()
    
    def set_budget(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Set Budget")
        dialog.geometry("300x150")
        
        ttk.Label(dialog, text="Monthly Budget:").grid(row=0, column=0, padx=10, pady=10)
        budget_entry = ttk.Entry(dialog, width=20)
        budget_entry.grid(row=0, column=1, padx=10, pady=10)
        budget_entry.insert(0, str(self.budgets['total']))
        
        def save_budget():
            try:
                budget = float(budget_entry.get())
                self.budgets['total'] = budget
                self.save_budgets()
                self.update_dashboard()
                dialog.destroy()
                messagebox.showinfo("Success", f"Budget set to ${budget:.2f}")
            except ValueError:
                messagebox.showerror("Error", "Please enter a valid amount")
        
        ttk.Button(dialog, text="Save", command=save_budget).grid(row=1, column=0, columnspan=2, pady=10)
    
    def export_csv(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            with open(filename, 'w', newline='') as csvfile:
                fieldnames = ['date', 'description', 'category', 'amount']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                
                writer.writeheader()
                for expense in self.expenses:
                    writer.writerow({
                        'date': expense['date'],
                        'description': expense['description'],
                        'category': expense['category'],
                        'amount': expense['amount']
                    })
            
            messagebox.showinfo("Success", f"Expenses exported to {filename}")
    
    def refresh_all(self):
        self.refresh_expense_list()
        self.update_dashboard()

def main():
    root = tk.Tk()
    app = ExpenseTrackerGUI(root)
    root.mainloop()

if __name__ == '__main__':
    main()
