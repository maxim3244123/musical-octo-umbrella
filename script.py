import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

DATA_FILE = "c:/Users/student/PyCharmMiscProject/weather_data.json"

# --- Работа с данными ---
def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_data(data):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

# --- Логика приложения ---
class WeatherDiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Дневник погоды")
        self.data = load_data()

        # Виджеты
        self.create_widgets()
        self.update_treeview()

    def create_widgets(self):
        # Поля ввода
        ttk.Label(self.root, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.entry_date = ttk.Entry(self.root)
        self.entry_date.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.root, text="Температура:").grid(row=1, column=0, padx=5, pady=5, sticky='e')
        self.entry_temp = ttk.Entry(self.root)
        self.entry_temp.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self.root, text="Описание:").grid(row=2, column=0, padx=5, pady=5, sticky='e')
        self.entry_desc = ttk.Entry(self.root)
        self.entry_desc.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(self.root, text="Осадки:").grid(row=3, column=0, padx=5, pady=5, sticky='e')
        self.rain_var = tk.BooleanVar()
        ttk.Checkbutton(self.root, text="Да", variable=self.rain_var).grid(row=3, column=1, padx=5, pady=5)

        # Кнопки
        ttk.Button(self.root, text="Добавить запись", command=self.add_record).grid(row=4, column=0, columnspan=2, pady=10)

        # Фильтры
        ttk.Label(self.root, text="Фильтр по дате:").grid(row=5, column=0, padx=5, sticky='e')
        self.filter_date = ttk.Entry(self.root)
        self.filter_date.grid(row=5, column=1, padx=5)

        ttk.Label(self.root, text="Фильтр по температуре (>):").grid(row=6, column=0, padx=5, sticky='e')
        self.filter_temp = ttk.Entry(self.root)
        self.filter_temp.grid(row=6, column=1, padx=5)

        ttk.Button(self.root, text="Применить фильтры", command=self.apply_filters).grid(row=7, column=0, columnspan=2)

        # Таблица (Treeview)
        self.tree = ttk.Treeview(self.root, columns=("date", "temp", "desc", "rain"), show='headings')
        self.tree.heading("date", text="Дата")
        self.tree.heading("temp", text="Температура")
        self.tree.heading("desc", text="Описание")
        self.tree.heading("rain", text="Осадки")
        self.tree.grid(row=8, column=0, columnspan=2, padx=5, pady=5)

    def validate_input(self):
        date = self.entry_date.get()
        temp = self.entry_temp.get()
        desc = self.entry_desc.get()

        try:
            datetime.strptime(date, '%Y-%m-%d')
            float(temp)
            if not desc.strip():
                raise ValueError("Описание не может быть пустым.")
            return True
        except ValueError as e:
            messagebox.showerror("Ошибка ввода", str(e))
            return False

    def add_record(self):
        if not self.validate_input():
            return

        record = {
            "date": self.entry_date.get(),
            "temperature": float(self.entry_temp.get()),
            "description": self.entry_desc.get(),
            "rain": self.rain_var.get()
        }

        self.data.append(record)
        save_data(self.data)

        # Очистка полей
        self.entry_date.delete(0, tk.END)
        self.entry_temp.delete(0, tk.END)
        self.entry_desc.delete(0, tk.END)
        self.rain_var.set(False)

        self.update_treeview()

    def update_treeview(self):
        for i in self.tree.get_children():
            self.tree.delete(i)

        for rec in self.data:
            rain_text = "Да" if rec["rain"] else "Нет"
            self.tree.insert("", tk.END,
                             values=(rec["date"], f"{rec['temperature']}°C", rec["description"], rain_text))

    def apply_filters(self):
        filter_date = self.filter_date.get()
        filter_temp = self.filter_temp.get()

        filtered = self.data.copy()

        if filter_date:
            try:
                datetime.strptime(filter_date, '%Y-%m-%d')
                filtered = [r for r in filtered if r["date"] == filter_date]
            except ValueError:
                messagebox.showerror("Ошибка", "Неверный формат даты для фильтра.")
                return

        if filter_temp:
            try:
                temp_val = float(filter_temp)
                filtered = [r for r in filtered if r["temperature"] > temp_val]
            except ValueError:
                messagebox.showerror("Ошибка", "Температура фильтра должна быть числом.")
                return

        for i in self.tree.get_children():
            self.tree.delete(i)

        for rec in filtered:
            rain_text = "Да" if rec["rain"] else "Нет"
            self.tree.insert("", tk.END,
                             values=(rec["date"], f"{rec['temperature']}°C", rec["description"], rain_text))


if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiaryApp(root)
    root.mainloop()