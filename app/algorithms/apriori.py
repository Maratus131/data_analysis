import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd


df = None

root = tk.Tk()
root.title("Алгоритм Apriori")
root.geometry("1000x720")

tree = ttk.Treeview(root, show="headings")
tree.pack(fill=tk.BOTH, expand=True)

control = tk.Frame(root)
control.pack(pady=8)

tk.Button(control, text="Загрузить файл", command=lambda: load_file()).pack(side=tk.LEFT, padx=5)
tk.Label(control, text="Минимальная поддержка:").pack(side=tk.LEFT)
entry_min_support = tk.Entry(control, width=10)
entry_min_support.insert(0, "0.2")
entry_min_support.pack(side=tk.LEFT, padx=5)
tk.Button(control, text="Запустить Apriori", command=lambda: run_apriori()).pack(side=tk.LEFT, padx=5)

apriori_result_tree = ttk.Treeview(root, columns=("set", "support"), show="headings", height=14)
apriori_result_tree.heading("set", text="Набор")
apriori_result_tree.heading("support", text="Поддержка")
apriori_result_tree.column("set", width=650, anchor="w")
apriori_result_tree.column("support", width=150, anchor="center")
apriori_result_tree.pack(fill=tk.BOTH, padx=10, pady=8)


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


def get_transactions():
    if df is None:
        raise ValueError("Сначала загрузите файл")

    if "Транзакция" not in df.columns:
        raise ValueError("В таблице нет столбца 'Транзакция'")

    transactions = []

    for value in df["Транзакция"]:
        items = str(value).split(",")
        items = [item.strip() for item in items if item.strip() != ""]
        items = sorted(set(items), key=int)

        if items:
            transactions.append(items)

    if not transactions:
        raise ValueError("Нет транзакций")

    return transactions


def calculate_support(transactions, itemset):
    count = 0
    itemset_set = set(itemset)

    for transaction in transactions:
        if itemset_set.issubset(set(transaction)):
            count += 1

    return count / len(transactions)


def generate_candidates(prev_sets, k):
    candidates = set()
    prev_list = sorted(prev_sets)

    for i in range(len(prev_list)):
        for j in range(i + 1, len(prev_list)):
            p = prev_list[i]
            q = prev_list[j]
            if p[:-1] == q[:-1] and p[-1] < q[-1]:
                new_candidate = p + (q[-1],)
                candidates.add(new_candidate)

    return candidates


def apriori(transactions, min_support):
    result = []

    item_counts = {}
    for transaction in transactions:
        for item in transaction:
            item_counts[item] = item_counts.get(item, 0) + 1

    L = set()
    for item, count in item_counts.items():
        support = count / len(transactions)
        if support >= min_support:
            itemset = (item,)
            L.add(itemset)
            result.append((itemset, support))

    k = 2
    while L:
        candidates = generate_candidates(L, k)
        new_L = set()

        for candidate in candidates:
            support = round(calculate_support(transactions, candidate), 2)
            if support >= min_support:
                new_L.add(candidate)
                result.append((candidate, support))

        L = new_L
        k += 1

    return result


def run_apriori():
    try:
        transactions = get_transactions()
        min_support = float(entry_min_support.get().strip())
        frequent_sets = apriori(transactions, min_support)
    except Exception as e:
        messagebox.showwarning("Ошибка", str(e))
        return

    apriori_result_tree.delete(*apriori_result_tree.get_children())

    for itemset, support in frequent_sets:
        items = "{" + ", ".join(itemset) + "}"
        apriori_result_tree.insert("", tk.END, values=(items, f"{support:.2f}"))


root.mainloop()
