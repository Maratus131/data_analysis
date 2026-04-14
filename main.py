import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox


class UnifiedLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Единое приложение: алгоритмы")
        self.root.geometry("680x420")
        self.processes = []

        container = tk.Frame(root, padx=20, pady=20)
        container.pack(fill=tk.BOTH, expand=True)

        tk.Label(container, text="Алгоритмы проекта", font=("Arial", 15, "bold")).pack(pady=(0, 12))

        self._add_button(container, "Корреляция / Регрессия / Интервалы", "correlation_regression_intervals.py")
        self._add_button(container, "1R", "one_r.py")
        self._add_button(container, "Naive Bayes", "naive_bayes.py")
        self._add_button(container, "K-Means", "kmeans.py")
        self._add_button(container, "Apriori", "apriori.py")

        tk.Label(
            container,
            text="Код декомпозирован в app/algorithms: один файл на алгоритм.",
            justify="center"
        ).pack(pady=(14, 0))

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _add_button(self, parent, title, script_name):
        tk.Button(
            parent,
            text=f"Открыть: {title}",
            width=64,
            command=lambda: self.run_script(script_name)
        ).pack(pady=5)

    @staticmethod
    def _script_path(script_name):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_dir, "app", "algorithms", script_name)

    def run_script(self, script_name):
        path = self._script_path(script_name)
        if not os.path.exists(path):
            messagebox.showerror("Ошибка", f"Файл не найден:\n{path}")
            return

        try:
            proc = subprocess.Popen([sys.executable, path])
            self.processes.append(proc)
        except Exception as exc:
            messagebox.showerror("Ошибка запуска", str(exc))

    def on_close(self):
        for proc in self.processes:
            if proc.poll() is None:
                proc.terminate()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    launcher = UnifiedLauncher(root)
    root.mainloop()
