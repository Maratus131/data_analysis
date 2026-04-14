import tkinter as tk
from tkinter import filedialog, messagebox

import pandas as pd


df = None

root = tk.Tk()
root.title("Алгоритм K-Means")
root.geometry("1050x760")

control = tk.Frame(root)
control.pack(pady=8)

tk.Button(control, text="Загрузить файл", command=lambda: load_file()).pack(side=tk.LEFT, padx=5)

tk.Label(control, text="Столбцы:").pack(side=tk.LEFT)
columns_listbox = tk.Listbox(control, selectmode=tk.MULTIPLE, height=5, exportselection=False, width=22)
columns_listbox.pack(side=tk.LEFT, padx=5)

tk.Label(control, text="k:").pack(side=tk.LEFT)
entry_k = tk.Entry(control, width=6)
entry_k.insert(0, "3")
entry_k.pack(side=tk.LEFT, padx=5)
tk.Button(control, text="Запустить K-Means", command=lambda: run_kmeans_clustering()).pack(side=tk.LEFT, padx=5)

tk.Label(control, text="max k:").pack(side=tk.LEFT)
entry_max_k = tk.Entry(control, width=6)
entry_max_k.insert(0, "8")
entry_max_k.pack(side=tk.LEFT, padx=5)
tk.Button(control, text="График V(k)", command=lambda: run_elbow_method()).pack(side=tk.LEFT, padx=5)

result_text = tk.Text(root, height=16, width=120, wrap="word")
result_text.pack(fill="x", padx=10, pady=8)
result_text.config(state="disabled")


def parse_float_value(value):
    return float(str(value).strip().replace(",", "."))


def distance_sq(point_a, point_b):
    total = 0.0
    for i in range(len(point_a)):
        d = point_a[i] - point_b[i]
        total += d * d
    return total


def get_kmeans_points():
    if df is None:
        raise ValueError("Сначала загрузите файл")

    selected_indexes = columns_listbox.curselection()
    if len(selected_indexes) < 2:
        raise ValueError("Выберите минимум 2 столбца")

    selected_columns = [columns_listbox.get(i) for i in selected_indexes]

    points = []
    for row_index, row in enumerate(df[selected_columns].itertuples(index=False, name=None), start=1):
        try:
            point = tuple(parse_float_value(value) for value in row)
            points.append(point)
        except Exception:
            raise ValueError(f"Строка {row_index}: не удалось преобразовать данные в число")

    if len(points) < 2:
        raise ValueError("Для кластеризации нужно минимум 2 точки")

    return points, selected_columns


def calculate_v(points, assignments, centroids):
    total = 0.0
    for i, point in enumerate(points):
        total += distance_sq(point, centroids[assignments[i]])
    return total


def run_kmeans_algorithm(points, k, max_iterations=100):
    if k < 1:
        raise ValueError("k должно быть >= 1")
    if k > len(points):
        raise ValueError("k не может быть больше количества точек")

    unique_points = []
    for p in points:
        if p not in unique_points:
            unique_points.append(p)

    if k > len(unique_points):
        raise ValueError("k больше количества уникальных точек")

    centroids = unique_points[:k]
    assignments = [-1] * len(points)
    iterations_done = 0

    for iteration in range(1, max_iterations + 1):
        iterations_done = iteration
        changed = False
        new_assignments = []

        for idx, point in enumerate(points):
            best_cluster = 0
            best_dist = distance_sq(point, centroids[0])
            for cluster_index in range(1, k):
                dist = distance_sq(point, centroids[cluster_index])
                if dist < best_dist:
                    best_dist = dist
                    best_cluster = cluster_index
            new_assignments.append(best_cluster)
            if best_cluster != assignments[idx]:
                changed = True

        assignments = new_assignments

        dimensions = len(points[0])
        cluster_sums = [[0.0] * dimensions for _ in range(k)]
        cluster_counts = [0] * k

        for idx, point in enumerate(points):
            c = assignments[idx]
            for dim_index in range(dimensions):
                cluster_sums[c][dim_index] += point[dim_index]
            cluster_counts[c] += 1

        new_centroids = []
        for cluster_index in range(k):
            if cluster_counts[cluster_index] == 0:
                new_centroids.append(centroids[cluster_index])
            else:
                centroid = []
                for dim_index in range(dimensions):
                    centroid.append(cluster_sums[cluster_index][dim_index] / cluster_counts[cluster_index])
                new_centroids.append(tuple(centroid))

        shift = 0.0
        for cluster_index in range(k):
            shift += distance_sq(centroids[cluster_index], new_centroids[cluster_index])

        centroids = new_centroids
        if not changed or shift < 1e-12:
            break

    return assignments, centroids, iterations_done


def map_points_to_canvas(points, width, height, pad=40):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x = min(xs)
    max_x = max(xs)
    min_y = min(ys)
    max_y = max(ys)

    if min_x == max_x:
        min_x -= 1.0
        max_x += 1.0
    if min_y == max_y:
        min_y -= 1.0
        max_y += 1.0

    def to_canvas(point):
        x_norm = (point[0] - min_x) / (max_x - min_x)
        y_norm = (point[1] - min_y) / (max_y - min_y)
        x_canvas = pad + x_norm * (width - 2 * pad)
        y_canvas = height - pad - y_norm * (height - 2 * pad)
        return x_canvas, y_canvas

    return to_canvas


def show_kmeans_plot(points, assignments, centroids, selected_columns):
    window = tk.Toplevel(root)
    window.title("K-Means: точечный график")
    width = 760
    height = 520
    canvas = tk.Canvas(window, width=width, height=height, bg="white")
    canvas.pack(padx=10, pady=10)

    points_2d = [(p[0], p[1]) for p in points]
    centroids_2d = [(c[0], c[1]) for c in centroids]

    to_canvas = map_points_to_canvas(points_2d + centroids_2d, width, height, pad=45)
    colors = ["#d32f2f", "#1976d2", "#388e3c", "#f57c00", "#7b1fa2", "#00796b", "#5d4037", "#455a64", "#c2185b"]

    grid_steps = 10
    xs = [p[0] for p in points_2d]
    ys = [p[1] for p in points_2d]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    for i in range(grid_steps + 1):
        x = 45 + i * (width - 45 - 20) / grid_steps
        canvas.create_line(x, 20, x, height - 45, fill="#cccccc", dash=(2, 4))
        value = min_x + i * (max_x - min_x) / grid_steps
        canvas.create_text(x, height - 40, text=f"{value:.2f}", font=("Arial", 9))

    for i in range(grid_steps + 1):
        y = 20 + i * (height - 20 - 45) / grid_steps
        canvas.create_line(45, y, width - 20, y, fill="#cccccc", dash=(2, 4))
        value = max_y - i * (max_y - min_y) / grid_steps
        canvas.create_text(30, y, text=f"{value:.2f}", font=("Arial", 9))

    canvas.create_rectangle(45, 20, width - 20, height - 45, outline="#888888")
    canvas.create_text(width / 2, height - 10, text=selected_columns[0], font=("Arial", 10))
    canvas.create_text(10, height / 2, text=selected_columns[1], angle=90, font=("Arial", 10))

    for i, point in enumerate(points_2d):
        cx, cy = to_canvas(point)
        color = colors[assignments[i] % len(colors)]
        canvas.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=color, outline="")

    for idx, centroid in enumerate(centroids_2d):
        cx, cy = to_canvas(centroid)
        color = colors[idx % len(colors)]
        size = 8
        canvas.create_line(cx - size, cy, cx + size, cy, fill=color, width=2)
        canvas.create_line(cx, cy - size, cx, cy + size, fill=color, width=2)


def show_elbow_plot(k_values, v_values):
    window = tk.Toplevel(root)
    window.title("Метод локтя: V(k)")
    width = 760
    height = 520
    canvas = tk.Canvas(window, width=width, height=height, bg="white")
    canvas.pack(padx=10, pady=10)

    min_k, max_k = min(k_values), max(k_values)
    min_v, max_v = min(v_values), max(v_values)
    if min_v == max_v:
        min_v -= 1.0
        max_v += 1.0

    left_pad = 60
    right_pad = 25
    top_pad = 20
    bottom_pad = 50

    def to_canvas(k_value, v_value):
        x_norm = 0 if max_k == min_k else (k_value - min_k) / (max_k - min_k)
        y_norm = (v_value - min_v) / (max_v - min_v)
        x = left_pad + x_norm * (width - left_pad - right_pad)
        y = height - bottom_pad - y_norm * (height - top_pad - bottom_pad)
        return x, y

    canvas.create_rectangle(left_pad, top_pad, width - right_pad, height - bottom_pad, outline="#888888")
    canvas.create_text(width / 2, height - 20, text="k (число кластеров)")
    canvas.create_text(20, height / 2, text="V", angle=90)

    points = [to_canvas(k, v) for k, v in zip(k_values, v_values)]
    for i in range(len(points) - 1):
        canvas.create_line(points[i][0], points[i][1], points[i + 1][0], points[i + 1][1], fill="#1565c0", width=2)

    for i, (x, y) in enumerate(points):
        canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#1565c0", outline="")
        canvas.create_text(x, y - 12, text=f"{v_values[i]:.2f}", font=("Arial", 9))
        canvas.create_text(x, height - bottom_pad + 15, text=str(k_values[i]), font=("Arial", 9))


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

    columns = df.columns.tolist()
    columns_listbox.delete(0, tk.END)
    for col in columns:
        columns_listbox.insert(tk.END, col)

    if len(columns) > 1:
        columns_listbox.selection_clear(0, tk.END)
        columns_listbox.selection_set(0)
        columns_listbox.selection_set(1)


def run_kmeans_clustering():
    try:
        points, selected_columns = get_kmeans_points()
        k = int(entry_k.get().strip())
        assignments, centroids, iterations_done = run_kmeans_algorithm(points, k)
        v_value = calculate_v(points, assignments, centroids)
    except Exception as e:
        messagebox.showwarning("Ошибка", str(e))
        return

    result_lines = [
        f"Выбранные столбцы: {', '.join(selected_columns)}",
        f"Количество итераций: {iterations_done}",
        f"Значение V: {v_value:.6f}",
        "",
        "Координаты центроидов:"
    ]

    for idx, centroid in enumerate(centroids, start=1):
        centroid_text = ", ".join(f"{value:.6f}" for value in centroid)
        result_lines.append(f"{idx}: ({centroid_text})")

    if len(selected_columns) > 2:
        result_lines.append("")
        result_lines.append(
            f"График показан в проекции по первым двум столбцам: {selected_columns[0]}, {selected_columns[1]}"
        )

    result_text.config(state="normal")
    result_text.delete("1.0", tk.END)
    result_text.insert(tk.END, "\n".join(result_lines))
    result_text.config(state="disabled")

    show_kmeans_plot(points, assignments, centroids, selected_columns)


def run_elbow_method():
    try:
        points, _ = get_kmeans_points()
        max_k = int(entry_max_k.get().strip())
        if max_k < 1:
            raise ValueError("max k должно быть >= 1")
    except Exception as e:
        messagebox.showwarning("Ошибка", str(e))
        return

    upper_k = min(max_k, len(points))
    k_values = []
    v_values = []

    for k in range(1, upper_k + 1):
        assignments, centroids, _ = run_kmeans_algorithm(points, k)
        k_values.append(k)
        v_values.append(calculate_v(points, assignments, centroids))

    show_elbow_plot(k_values, v_values)


root.mainloop()
