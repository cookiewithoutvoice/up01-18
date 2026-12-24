import tkinter as tk
import getpass
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(BASE_DIR, "istoriya_telefon.txt")
LOG_FILE = os.path.join(BASE_DIR, "zhurnal_telefon.log")

VERSION = "v0.2.1_dev"

root = tk.Tk()
root.title("Фармдистрибьютор «Серия»")
root.geometry("360x600")

tk.Label(root, text="Фармдистрибьютор «Серия»", font=("Arial", 12, "bold")).pack(pady=(8, 0))
tk.Label(root, text=f"Версия: {VERSION}", font=("Arial", 9), fg="gray").pack()

tk.Label(root, text="Препарат").pack(pady=(8, 0))
entry_product = tk.Entry(root)
entry_product.pack()

tk.Label(root, text="Упаковки").pack(pady=(8, 0))
entry_qty = tk.Entry(root)
entry_qty.pack()

tk.Label(root, text="Холод").pack(pady=(8, 0))
entry_cold = tk.Entry(root)
entry_cold.pack()

tk.Label(root, text="Сотрудник").pack(pady=(8, 0))
entry_employee = tk.Entry(root)
entry_employee.pack()
try:
    entry_employee.insert(0, getpass.getuser())
except Exception:
    pass

def make_history_line(time_str, employee, product, qty, cold, phrase):
    parts = [time_str, employee, product, qty, cold]
    parts = [p for p in parts if p != ""]
    return ", ".join(parts) + f" — {phrase}"

def make_log_line(level, time_str, employee, phrase):
    parts = [time_str, employee, phrase]
    parts = [p for p in parts if p != ""]
    return f"[{level}] " + ", ".join(parts)

def write_log(level, time_str, employee, phrase):
    line = make_log_line(level, time_str, employee, phrase)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def append_history(line):
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")

def refresh_history():
    history_text.delete("1.0", "end")
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    else:
        lines = []
    if lines:
        history_text.insert("1.0", "\n".join(lines) + "\n")
    else:
        history_text.insert("1.0", "История пуста")

def calculate():
    product = entry_product.get().strip()
    qty_str = entry_qty.get().strip()
    cold = entry_cold.get().strip()
    employee = entry_employee.get().strip()

    time_str = datetime.now().strftime("%H:%M")

    valid = True
    if not product:
        valid = False
    try:
        qty = int(qty_str)
        if qty <= 0:
            valid = False
    except ValueError:
        valid = False
    if cold.lower() not in ("да", "нет"):
        valid = False

    if not valid:
        phrase = "Ввод не принят"
        result_label.config(text=phrase)
        write_log("ERROR", time_str, employee, phrase)
        return

    total = qty * 140
    if cold.lower() == "да":
        total += 800
    phrase = f"Отгрузка серии: {total}"
    result_label.config(text=phrase)

    line = make_history_line(time_str, employee, product, qty_str, cold, phrase)
    append_history(line)
    write_log("INFO", time_str, employee, phrase)
    refresh_history()

def clear_history():
    with open(HISTORY_FILE, "w", encoding="utf-8"):
        pass
    result_label.config(text="")
    refresh_history()
    time_str = datetime.now().strftime("%H:%M")
    employee = entry_employee.get().strip()
    write_log("INFO", time_str, employee, "Очистка истории")

btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)
tk.Button(btn_frame, text="Рассчитать", command=calculate).pack(side="left", padx=5)
tk.Button(btn_frame, text="Очистить", command=clear_history).pack(side="left", padx=5)

result_label = tk.Label(root, text="", font=("Arial", 11, "bold"))
result_label.pack(pady=6)

tk.Label(root, text="История").pack()
history_text = tk.Text(root, height=12, width=40)
history_text.pack()

refresh_history()
root.mainloop()