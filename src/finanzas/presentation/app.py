"""Tkinter desktop UI for the personal finance application."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from decimal import Decimal, InvalidOperation
from finanzas.domain.models import Transaction, TransactionType
from finanzas.application.finance_service import FinanceService


class FinanceApp:
    CATEGORIES = {
        TransactionType.INCOME: ["Salario", "Honorarios", "Ventas", "Otros ingresos"],
        TransactionType.EXPENSE: ["Vivienda", "Alimentación", "Transporte", "Servicios", "Salud", "Entretenimiento", "Otros gastos"],
    }


    def __init__(self, root: tk.Tk, service: FinanceService) -> None:
        self._root = root
        self._service = service
        self._root.title("Finanzas personales")
        self._root.geometry("1000x700")
        self._root.minsize(850, 620)
        self._selected_month = date.today().strftime("%Y-%m")
        self._build_ui()
        self._refresh()

    def _build_ui(self) -> None:
        self._root.configure(bg="#f3f6fa")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f3f6fa")
        style.configure("TLabel", background="#f3f6fa", font=("Sans", 10))
        style.configure("Header.TLabel", font=("Sans", 20, "bold"), foreground="#172b4d")
        style.configure("Card.TLabel", font=("Sans", 11), foreground="#516173")
        style.configure("Value.TLabel", font=("Sans", 18, "bold"), foreground="#172b4d")
        style.configure("Treeview", rowheight=28, font=("Sans", 10))
        style.configure("Treeview.Heading", font=("Sans", 10, "bold"))

        main = ttk.Frame(self._root, padding=18)
        main.pack(fill="both", expand=True)
        ttk.Label(main, text="Mis finanzas", style="Header.TLabel").pack(anchor="w")
        month_bar = ttk.Frame(main)
        month_bar.pack(fill="x", pady=(10, 16))
        ttk.Label(month_bar, text="Mes (AAAA-MM):").pack(side="left")
        self.month_var = tk.StringVar(value=self._selected_month)
        month_entry = ttk.Entry(month_bar, textvariable=self.month_var, width=9)
        month_entry.pack(side="left", padx=8)
        month_entry.bind("<Return>", lambda _event: self._refresh())
        ttk.Button(month_bar, text="Consultar", command=self._refresh).pack(side="left")

        cards = ttk.Frame(main)
        cards.pack(fill="x", pady=(0, 12))
        self.income_label = self._create_card(cards, "Ingresos", 0)
        self.expenses_label = self._create_card(cards, "Gastos", 1)
        self.balance_label = self._create_card(cards, "Balance", 2)
        self.percent_label = self._create_card(cards, "Saldo / ingresos", 3)

        self.alert_label = ttk.Label(main, text="", font=("Sans", 11, "bold"), wraplength=950)
        self.alert_label.pack(fill="x", pady=(0, 10))

        form = ttk.LabelFrame(main, text="Registrar movimiento", padding=10)
        form.pack(fill="x", pady=(0, 12))
        self.type_var = tk.StringVar(value=TransactionType.EXPENSE.value)
        self.amount_var = tk.StringVar()
        self.category_var = tk.StringVar(value=self.CATEGORIES[TransactionType.EXPENSE][0])
        self.description_var = tk.StringVar()
        self.date_var = tk.StringVar(value=date.today().isoformat())
        ttk.Label(form, text="Tipo").grid(row=0, column=0, sticky="w")
        type_combo = ttk.Combobox(form, textvariable=self.type_var, values=[t.value for t in TransactionType], state="readonly", width=12)
        type_combo.grid(row=1, column=0, padx=(0, 10), sticky="ew")
        type_combo.bind("<<ComboboxSelected>>", self._update_categories)
        ttk.Label(form, text="Monto (COP)").grid(row=0, column=1, sticky="w")
        ttk.Entry(form, textvariable=self.amount_var, width=15).grid(row=1, column=1, padx=(0, 10), sticky="ew")
        ttk.Label(form, text="Categoría").grid(row=0, column=2, sticky="w")
        self.category_combo = ttk.Combobox(form, textvariable=self.category_var, values=self.CATEGORIES[TransactionType.EXPENSE], width=18)
        self.category_combo.grid(row=1, column=2, padx=(0, 10), sticky="ew")
        ttk.Label(form, text="Fecha (AAAA-MM-DD)").grid(row=0, column=3, sticky="w")
        ttk.Entry(form, textvariable=self.date_var, width=13).grid(row=1, column=3, padx=(0, 10), sticky="ew")
        ttk.Label(form, text="Descripción").grid(row=0, column=4, sticky="w")
        ttk.Entry(form, textvariable=self.description_var).grid(row=1, column=4, padx=(0, 10), sticky="ew")
        ttk.Button(form, text="Agregar", command=self._add_transaction).grid(row=1, column=5)
        for col in range(5):
            form.columnconfigure(col, weight=1)

        transactions_frame = ttk.LabelFrame(main, text="Movimientos del mes", padding=8)
        transactions_frame.pack(fill="both", expand=True)
        columns = ("date", "type", "amount", "category", "description")
        self.table = ttk.Treeview(transactions_frame, columns=columns, show="headings")
        headers = {"date": "Fecha", "type": "Tipo", "amount": "Monto", "category": "Categoría", "description": "Descripción"}
        widths = {"date": 105, "type": 90, "amount": 140, "category": 150, "description": 350}
        for column in columns:
            self.table.heading(column, text=headers[column])
            self.table.column(column, width=widths[column], anchor="w")
        self.table.pack(fill="both", expand=True, side="left")
        scrollbar = ttk.Scrollbar(transactions_frame, orient="vertical", command=self.table.yview)
        scrollbar.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scrollbar.set)
        ttk.Button(main, text="Eliminar movimiento seleccionado", command=self._delete_selected).pack(anchor="e", pady=(8, 0))

    def _create_card(self, parent: ttk.Frame, title: str, column: int) -> ttk.Label:
        card = ttk.Frame(parent, padding=12, relief="groove")
        card.grid(row=0, column=column, sticky="nsew", padx=4)
        ttk.Label(card, text=title, style="Card.TLabel").pack(anchor="w")
        value_label = ttk.Label(card, text="$0 COP", style="Value.TLabel")
        value_label.pack(anchor="w", pady=(6, 0))
        parent.columnconfigure(column, weight=1)
        return value_label

    def _update_categories(self, _event=None) -> None:
        transaction_type = TransactionType(self.type_var.get())
        categories = self.CATEGORIES[transaction_type]
        self.category_combo.configure(values=categories)
        self.category_var.set(categories[0])

    @staticmethod
    def _format_money(value: Decimal) -> str:
        formatted = f"{value:,.0f}".replace(",", ".")
        return f"${formatted} COP"

    def _refresh(self) -> None:
        try:
            year_month = self.month_var.get().strip()
            year_text, month_text = year_month.split("-")
            year, month = int(year_text), int(month_text)
            if len(year_text) != 4 or not 1 <= month <= 12:
                raise ValueError
        except (ValueError, TypeError):
            messagebox.showerror("Mes inválido", "Ingresa un mes válido en formato AAAA-MM (por ejemplo, 2026-11).")
            return
        transactions = self._service.get_transactions(year, month)
        summary = self._service.get_monthly_summary(year, month)
        self.income_label.configure(text=self._format_money(summary.income))
        self.expenses_label.configure(text=self._format_money(summary.expenses))
        self.balance_label.configure(text=self._format_money(summary.balance))
        self.percent_label.configure(text=f"{summary.remaining_percentage:.2f}%" if summary.remaining_percentage is not None else "—")
        if summary.alert_triggered:
            self.alert_label.configure(text=f"⚠ ALERTA: Tu balance es igual o inferior al {summary.alert_threshold:,.0f} COP ({summary.remaining_percentage:.2f}% de tus ingresos). Considera revisar tus gastos.", foreground="#b45309")
        elif summary.income == 0:
            self.alert_label.configure(text="Registra ingresos para activar el seguimiento del umbral de alerta.", foreground="#516173")
        else:
            self.alert_label.configure(text="✓ Balance por encima del umbral de alerta.", foreground="#18794e")
        for row_id in self.table.get_children():
            self.table.delete(row_id)
        for transaction in transactions:
            self.table.insert("", "end", iid=str(transaction.transaction_id), values=(
                transaction.transaction_date.isoformat(), transaction.transaction_type.value,
                self._format_money(transaction.amount), transaction.category, transaction.description))

    def _add_transaction(self) -> None:
        try:
            amount = Decimal(self.amount_var.get().strip().replace(",", "."))
            transaction_date = date.fromisoformat(self.date_var.get().strip())
            transaction = Transaction(None, TransactionType(self.type_var.get()), amount,
                                   self.category_var.get(), self.description_var.get().strip(), transaction_date)
            self._service.add_transaction(transaction)
            self.amount_var.set("")
            self.description_var.set("")
            self.month_var.set(transaction_date.strftime("%Y-%m"))
            self._refresh()
        except (InvalidOperation, ValueError) as error:
            messagebox.showerror("Datos inválidos", str(error) or "Verifica el monto y la fecha ingresados.")

    def _delete_selected(self) -> None:
        selected = self.table.selection()
        if not selected:
            messagebox.showinfo("Selecciona un movimiento", "Selecciona un movimiento de la tabla para eliminarlo.")
            return
        if messagebox.askyesno("Confirmar eliminación", "¿Deseas eliminar el movimiento seleccionado?"):
            self._service.delete_transaction(int(selected[0]))
            self._refresh()
