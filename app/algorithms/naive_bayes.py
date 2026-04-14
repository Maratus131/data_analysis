import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd


df = None
feature_selectors = {}

root = tk.Tk()
root.title("Алгоритм Naive Bayes")
root.geometry("1100x760")

tree = ttk.Treeview(root, show="headings")
tree.pack(fill=tk.BOTH, expand=True)

control = tk.Frame(root)
control.pack(pady=8)

tk.Button(control, text="Загрузить файл", command=lambda: load_file()).pack(side=tk.LEFT, padx=5)
tk.Label(control, text="Зависимый признак (Y):").pack(side=tk.LEFT)
cb_y = ttk.Combobox(control, state="readonly", width=20)
cb_y.pack(side=tk.LEFT, padx=5)
tk.Button(control, text="Создать признаки", command=lambda: create_nb_selectors()).pack(side=tk.LEFT, padx=5)
tk.Button(control, text="Запустить Naive Bayes", command=lambda: run_naive_bayes()).pack(side=tk.LEFT, padx=5)

nb_features_frame = tk.LabelFrame(root, text="Выбор значений признаков")
nb_features_frame.pack(fill="x", padx=10, pady=10)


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
    cb_y["values"] = columns
    if columns:
        cb_y.current(0)


def create_nb_selectors():
    global feature_selectors
    feature_selectors.clear()

    for widget in nb_features_frame.winfo_children():
        widget.destroy()

    y_col = cb_y.get()
    if not y_col or df is None:
        return

    for col in df.columns:
        if col == y_col:
            continue

        frame_col = tk.Frame(nb_features_frame)
        frame_col.pack(side=tk.LEFT, padx=5)

        tk.Label(frame_col, text=col).pack()
        cb = ttk.Combobox(frame_col, state="readonly", width=12)
        cb["values"] = sorted(df[col].unique().tolist())
        cb.pack()

        if len(cb["values"]) > 0:
            cb.current(0)

        feature_selectors[col] = cb


def run_naive_bayes():
    if df is None:
        messagebox.showwarning("Ошибка", "Сначала загрузите файл")
        return

    y_col = cb_y.get()
    if not y_col:
        messagebox.showwarning("Ошибка", "Выберите зависимый признак (Y)")
        return

    if not feature_selectors:
        messagebox.showwarning("Ошибка", "Создайте признаки")
        return

    total_rows = len(df)
    class_counts = df[y_col].value_counts()
    results = {}
    calculation_log = "Процесс расчета:\n\n"

    for class_value in class_counts.index:
        count_class = class_counts[class_value]
        prior = count_class / total_rows

        likelihood = 1.0
        log_parts = [f"P({y_col}={class_value}) = {count_class}/{total_rows}"]

        for feature, cb in feature_selectors.items():
            selected_value = cb.get()
            subset = df[df[y_col] == class_value]
            count_feature = len(subset[subset[feature] == selected_value])

            prob = count_feature / count_class
            likelihood *= prob

            log_parts.append(f"P({feature}={selected_value} | {class_value}) = {count_feature}/{count_class}")

        posterior_raw = likelihood * prior
        results[class_value] = posterior_raw

        calculation_log += f"--- Класс {class_value} ---\n" + " * ".join(log_parts) + f"\n= {posterior_raw:.4f} / P(E)\n\n"

    total_prob_sum = sum(results.values())

    if total_prob_sum == 0:
        messagebox.showerror("Ошибка", "Вероятность всех исходов равна 0. Возможно, данных слишком мало.")
        return

    calculation_log += "Итоговые вероятности (после деления на P(E)):\n"
    for class_value in results:
        normalized_prob = results[class_value] / total_prob_sum
        calculation_log += f"{class_value}: {normalized_prob:.3f} ({normalized_prob * 100:.1f}%)\n"

    result_window = tk.Toplevel(root)
    result_window.title("Результаты расчетов")

    text_area = tk.Text(result_window, wrap="word", width=80, height=26)
    text_area.insert(tk.END, calculation_log)
    text_area.config(state="disabled")
    text_area.pack(padx=10, pady=10)


root.mainloop()
