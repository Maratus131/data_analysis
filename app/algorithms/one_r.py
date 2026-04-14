import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd


df = None

root = tk.Tk()
root.title("Алгоритм 1R")
root.geometry("1000x700")

tree = ttk.Treeview(root, show="headings")
tree.pack(fill=tk.BOTH, expand=True)

control_frame = tk.Frame(root)
control_frame.pack(pady=8)

tk.Button(control_frame, text="Загрузить файл", command=lambda: load_file()).pack(side=tk.LEFT, padx=5)

tk.Label(control_frame, text="X:").pack(side=tk.LEFT)
cb_x = ttk.Combobox(control_frame, state="readonly", width=15)
cb_x.pack(side=tk.LEFT, padx=5)

tk.Label(control_frame, text="Y:").pack(side=tk.LEFT)
cb_y = ttk.Combobox(control_frame, state="readonly", width=15)
cb_y.pack(side=tk.LEFT, padx=5)

tk.Button(control_frame, text="Построить 1R", command=lambda: run_1r()).pack(side=tk.LEFT, padx=5)

rules_tree = ttk.Treeview(root, columns=("rule", "error"), show="headings", height=12)
rules_tree.heading("rule", text="Правило")
rules_tree.heading("error", text="Ошибка")
rules_tree.column("rule", width=700, anchor="w")
rules_tree.column("error", width=120, anchor="center")
rules_tree.pack(fill=tk.BOTH, padx=10, pady=10)


def load_file():
    global df

    file_path = filedialog.askopenfilename(
        title="Выберите Excel файл",
        filetypes=[("Excel files", "*.xlsx *.xls")]
    )
    if not file_path:
        return

    try:
        df = pd.read_excel(file_path)
        df = df.loc[:, df.columns.notna()]
        df = df.loc[:, df.columns.astype(str).str.strip() != ""]
        df = df.loc[:, ~df.columns.astype(str).str.contains("^Unnamed")]
        df = df.dropna(axis=1, how="all")
        df = df.astype(str)
        df.columns = df.columns.str.strip()
        df = df.apply(lambda col: col.str.strip())
    except Exception as e:
        messagebox.showerror("Ошибка", f"Ошибка загрузки:\n{e}")
        return

    tree.delete(*tree.get_children())
    tree["columns"] = list(df.columns)

    for col in df.columns:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="center")

    for row in df.itertuples(index=False):
        tree.insert("", tk.END, values=row)

    columns = df.columns.tolist()
    cb_x["values"] = columns
    cb_y["values"] = columns

    if columns:
        cb_x.current(0)
        cb_y.current(1 if len(columns) > 1 else 0)


def run_1r():
    if df is None:
        messagebox.showwarning("Ошибка", "Сначала загрузите файл")
        return

    x_col = cb_x.get()
    y_col = cb_y.get()

    if not x_col or not y_col:
        messagebox.showwarning("Ошибка", "Выберите X и Y")
        return

    if x_col == y_col:
        messagebox.showwarning("Ошибка", "X и Y должны быть разными")
        return

    rules_tree.delete(*rules_tree.get_children())

    for value, group in df.groupby(x_col):
        counts = group[y_col].value_counts()
        best_class = counts.idxmax()
        best_count = counts.max()
        total = len(group)
        error = total - best_count
        rule_text = f"Если ({x_col}={value}), то {y_col}={best_class}"
        error_text = f"{error}/{total}"
        rules_tree.insert("", tk.END, values=(rule_text, error_text))


root.mainloop()
