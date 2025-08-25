import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
from collections import defaultdict
import heapq

class FinanceTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Finance Tracker")
        self.root.geometry("900x600")

        # Database setup
        self.conn = sqlite3.connect('finance.db')
        self.create_tables()

        # Data structures for analytics
        self.expense_heap = []
        self.category_graph = defaultdict(float)

        # GUI setup
        self.setup_ui()

        # Load initial data
        self.load_transactions()
        self.update_analytics()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT
            )
        ''')
        self.conn.commit()

    def setup_ui(self):
        # Notebook for multiple tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Transaction tab
        self.transaction_frame = ttk.Frame(self.notebook)  # fixed name
        self.notebook.add(self.transaction_frame, text="Transactions")

        # Add transaction frame
        add_frame = ttk.LabelFrame(self.transaction_frame, text="Add Transactions")
        add_frame.pack(pady=10, padx=10, fill=tk.X)

        # Transaction type
        ttk.Label(add_frame, text="Type:").grid(row=0, column=0, padx=5, pady=5)
        self.type_var = tk.StringVar(value="Expense")
        ttk.Combobox(add_frame, textvariable=self.type_var, values=["Expense", "Income"]).grid(row=0, column=1, padx=5, pady=5)

        # Amount
        ttk.Label(add_frame, text="Amount:").grid(row=0, column=2, padx=5, pady=5)
        self.amount_entry = ttk.Entry(add_frame)
        self.amount_entry.grid(row=0, column=3, padx=5, pady=5)

        # Category
        ttk.Label(add_frame, text="Category:").grid(row=1, column=0, padx=5, pady=5)
        self.category_entry = ttk.Entry(add_frame)
        self.category_entry.grid(row=1, column=1, padx=5, pady=5)

        # Date
        ttk.Label(add_frame, text="Date (YYYY-MM-DD):").grid(row=1, column=2, padx=5, pady=5)
        self.date_entry = ttk.Entry(add_frame)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=1, column=3, padx=5, pady=5)

        # Description
        ttk.Label(add_frame, text="Description:").grid(row=2, column=0, padx=5, pady=5)
        self.desc_entry = ttk.Entry(add_frame)
        self.desc_entry.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky=tk.EW)

        # Add button
        ttk.Button(add_frame, text="Add Transaction", command=self.add_transaction).grid(row=3, column=0, columnspan=4, pady=10)

        # Transaction tree
        self.transaction_tree = ttk.Treeview(self.transaction_frame,
                                             columns=("ID", "Type", "Amount", "Category", "Date", "Description"),
                                             show="headings")
        for col in ("ID", "Type", "Amount", "Category", "Date", "Description"):
            self.transaction_tree.heading(col, text=col)
        self.transaction_tree.column("ID", width=50)
        self.transaction_tree.column("Type", width=80)
        self.transaction_tree.column("Amount", width=100)
        self.transaction_tree.column("Category", width=120)
        self.transaction_tree.column("Date", width=100)
        self.transaction_tree.column("Description", width=200)

        self.transaction_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Delete button
        ttk.Button(self.transaction_frame, text="Delete Selected", command=self.delete_transaction).pack(pady=5)

        # Analytics tab
        self.analytics_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.analytics_frame, text="Analytics")

        # Summary frame
        summary_frame = ttk.LabelFrame(self.analytics_frame, text="Summary")
        summary_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(summary_frame, text="Total Income:").grid(row=0, column=0, padx=5, pady=5)
        self.total_income_label = ttk.Label(summary_frame, text="$0.00")
        self.total_income_label.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(summary_frame, text="Total Expenses:").grid(row=0, column=2, padx=5, pady=5)
        self.total_expense_label = ttk.Label(summary_frame, text="$0.00")
        self.total_expense_label.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(summary_frame, text="Total Balance:").grid(row=0, column=4, padx=5, pady=5)
        self.total_balance_label = ttk.Label(summary_frame, text="$0.00")
        self.total_balance_label.grid(row=0, column=5, padx=5, pady=5)

        # Top expenses
        top_frame = ttk.LabelFrame(self.analytics_frame, text="Top 5 Expenses")
        top_frame.pack(fill=tk.X, padx=10, pady=10)
        self.top_expenses_text = tk.Text(top_frame, height=5, wrap=tk.WORD)
        self.top_expenses_text.pack(fill=tk.X, padx=5, pady=5)

        # Category breakdown
        cat_frame = ttk.LabelFrame(self.analytics_frame, text="Category Breakdown")
        cat_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.category_tree = ttk.Treeview(cat_frame, columns=("Category", "Amount"), show="headings")
        self.category_tree.heading("Category", text="Category")
        self.category_tree.heading("Amount", text="Amount")
        self.category_tree.column("Category", width=200)
        self.category_tree.column("Amount", width=200)
        self.category_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def add_transaction(self):
        try:
            trans_type = self.type_var.get()
            amount = float(self.amount_entry.get())
            category = self.category_entry.get()
            date = self.date_entry.get()
            description = self.desc_entry.get()

            datetime.strptime(date, "%Y-%m-%d")  # validate date

            cursor = self.conn.cursor()
            cursor.execute('''
                INSERT INTO transactions (type, amount, category, date, description)
                VALUES (?, ?, ?, ?, ?)
            ''', (trans_type, amount, category, date, description))
            self.conn.commit()

            self.load_transactions()
            self.update_analytics()

            # Clear fields
            self.amount_entry.delete(0, tk.END)
            self.category_entry.delete(0, tk.END)
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
            self.desc_entry.delete(0, tk.END)

        except ValueError as e:
            messagebox.showerror("Error", f"Invalid input: {str(e)}")

    def delete_transaction(self):
        selected = self.transaction_tree.selection()
        if not selected:
            return
        trans_id = self.transaction_tree.item(selected[0])['values'][0]
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM transactions WHERE id = ?', (trans_id,))
        self.conn.commit()

        self.load_transactions()
        self.update_analytics()

    def load_transactions(self):
        self.transaction_tree.delete(*self.transaction_tree.get_children())
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM transactions ORDER BY date DESC')
        transactions = cursor.fetchall()
        for trans in transactions:
            self.transaction_tree.insert("", tk.END, values=trans)

    def update_analytics(self):
        cursor = self.conn.cursor()

        cursor.execute('SELECT SUM(amount) FROM transactions WHERE type = "Income"')
        total_income = cursor.fetchone()[0] or 0

        cursor.execute('SELECT SUM(amount) FROM transactions WHERE type = "Expense"')
        total_expense = cursor.fetchone()[0] or 0

        balance = total_income - total_expense
        self.total_income_label.config(text=f"${total_income:.2f}")
        self.total_expense_label.config(text=f"${total_expense:.2f}")
        self.total_balance_label.config(text=f"${balance:.2f}")

        # Top expenses
        self.expense_heap = []
        cursor.execute('SELECT amount, category, description FROM transactions WHERE type = "Expense"')
        expenses = cursor.fetchall()
        for amount, category, description in expenses:
            heapq.heappush(self.expense_heap, (-amount, category, description))

        self.top_expenses_text.config(state=tk.NORMAL)
        self.top_expenses_text.delete(1.0, tk.END)
        for i in range(min(5, len(self.expense_heap))):
            amount, category, description = heapq.heappop(self.expense_heap)
            self.top_expenses_text.insert(tk.END, f"${-amount:.2f} - {category}: {description}\n")
        self.top_expenses_text.config(state=tk.DISABLED)

        #Category breakdown
        self.category_graph.clear()
        cursor.execute('SELECT category, SUM(amount) FROM transactions GROUP BY category')
        for category, amount in cursor.fetchall():
            self.category_graph[category] = amount

        self.category_tree.delete(*self.category_tree.get_children())
        for category, amount in sorted(self.category_graph.items(), key=lambda x: x[1], reverse=True):
            self.category_tree.insert("", tk.END, values=(category, f"${amount:.2f}"))

    def __del__(self):
        self.conn.close()

if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceTracker(root)
    root.mainloop()
