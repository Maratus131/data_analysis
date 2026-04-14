import math
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import matplotlib.pyplot as plt
import pandas as pd


df = None


def pearson(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n

    num = sum((x[i] - mx) * (y[i] - my) for i in range(n))
    den = math.sqrt(
        sum((x[i] - mx) ** 2 for i in range(n)) *
        sum((y[i] - my) ** 2 for i in range(n))
    )
    return num / den


def calc_trend_line(x, y):
    n = len(x)
    sum_x = sum(x)
    sum_y = sum(y)
    sum_x2 = sum((x[i] ** 2) for i in range(n))
    sum_xy = sum(x[i] * y[i] for i in range(n))

    k = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x ** 2)
    b = (sum_y - k * sum_x) / n

    return k, b


root = tk.Tk()
root.title("Корреляция / Регрессия / Интервалы")
root.geometry("900x560")

tree = ttk.Treeview(root, show="headings")
tree.pack(fill=tk.BOTH, expand=True)

frame = tk.Frame(root)
frame.pack(pady=5)

tk.Label(frame, text="X:").pack(side=tk.LEFT)
cb_x = ttk.Combobox(frame, state="readonly")
cb_x.pack(side=tk.LEFT, padx=5)

tk.Label(frame, text="Y:").pack(side=tk.LEFT)
cb_y = ttk.Combobox(frame, state="readonly")
cb_y.pack(side=tk.LEFT, padx=5)

result_label = tk.Label(root, text="Коэффициент корреляции:")
result_label.pack(pady=10)

interval_frame = tk.Frame(root)
interval_frame.pack(pady=10)

tk.Label(interval_frame, text="Столбец для интервалов:").pack(side=tk.LEFT)
cb_interval = ttk.Combobox(interval_frame, state="readonly")
cb_interval.pack(side=tk.LEFT, padx=5)

tk.Label(interval_frame, text="Количество интервалов:").pack(side=tk.LEFT)
entry_intervals = tk.Entry(interval_frame, width=5)
entry_intervals.pack(side=tk.LEFT, padx=5)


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
        df = df.iloc[:, 0:5]

        for col in df.select_dtypes(include=["number"]).columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось загрузить файл:\n{e}")
        return

    tree.delete(*tree.get_children())

    tree["columns"] = list(df.columns)
    for col in df.columns:
        tree.heading(col, text=col)
        tree.column(col, width=120, anchor="center", stretch=False)

    for _, row in df.iterrows():
        tree.insert("", tk.END, values=list(row))

    columns = list(df.columns)
    cb_x["values"] = columns
    cb_y["values"] = columns
    cb_interval["values"] = columns


def calc():
    if df is None:
        messagebox.showwarning("Ошибка", "Сначала загрузите файл")
        return

    if not cb_x.get() or not cb_y.get():
        messagebox.showwarning("Ошибка", "Выберите столбцы")
        return

    if cb_x.get() == cb_y.get():
        messagebox.showwarning("Ошибка", "Выберите два разных столбца")
        return

    try:
        x = df[cb_x.get()].astype(float).dropna().tolist()
        y = df[cb_y.get()].astype(float).dropna().tolist()
    except Exception:
        messagebox.showerror("Ошибка", "Выберите числовые столбцы")
        return

    r = pearson(x, y)

    k, b = calc_trend_line(x, y)
    y_trend = [k * xi + b for xi in x]

    result_label.config(
        text=f"Коэффициент корреляции ({cb_x.get()}, {cb_y.get()}): {r:.4f}\n"
             f"Уравнение линейной регрессии: y = {k:.4f}x + {b:.4f}"
    )

    plt.figure()
    plt.scatter(x, y, label="Данные")
    plt.plot(x, y_trend, linestyle="--", color="red", label="Линия тренда")
    plt.xlabel(cb_x.get())
    plt.ylabel(cb_y.get())
    plt.title(f"Зависимость (r = {r:.4f})")
    plt.legend()
    plt.grid(True)
    plt.show()


def calculate_intervals():
    if df is None:
        messagebox.showwarning("Ошибка", "Сначала загрузите файл")
        return

    if not cb_interval.get():
        messagebox.showwarning("Ошибка", "Выберите столбец")
        return

    try:
        k = int(entry_intervals.get())
        if k <= 0:
            raise ValueError
    except Exception:
        messagebox.showerror("Ошибка", "Введите корректное количество интервалов")
        return

    try:
        data = df[cb_interval.get()].astype(float).dropna().tolist()
    except Exception:
        messagebox.showerror("Ошибка", "Столбец должен быть числовым")
        return

    if len(data) == 0:
        messagebox.showerror("Ошибка", "Столбец содержит только NaN")
        return

    counts, bins, _ = plt.hist(data, bins=k)
    plt.title(f"Гистограмма для {cb_interval.get()}")
    plt.xlabel("Интервалы")
    plt.ylabel("Количество")
    plt.grid(True)
    plt.show()

    win = tk.Toplevel(root)
    win.title("Интервалы")

    table = ttk.Treeview(win, columns=("Интервал", "Количество"), show="headings")
    table.pack(fill=tk.BOTH, expand=True)

    table.heading("Интервал", text="Интервал")
    table.heading("Количество", text="Количество")

    for i in range(len(counts)):
        left = bins[i]
        right = bins[i + 1]
        if i == len(counts) - 1:
            interval_str = f"[{left:.2f} ; {right:.2f}]"
        else:
            interval_str = f"[{left:.2f} ; {right:.2f})"
        table.insert("", tk.END, values=(interval_str, int(counts[i])))


tk.Button(frame, text="Загрузить файл", command=load_file).pack(side=tk.LEFT, padx=5)
tk.Button(frame, text="Рассчитать корреляцию", command=calc).pack(side=tk.LEFT, padx=10)
tk.Button(interval_frame, text="Рассчитать интервалы", command=calculate_intervals).pack(side=tk.LEFT, padx=10)

root.mainloop()
