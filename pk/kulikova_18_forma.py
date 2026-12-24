import tkinter as tk
import getpass
import kulikova_18_raschet as raschet

root = tk.Tk()
root.title("Фармдистрибьютор «Серия»")
root.geometry("560x520")

tk.Label(root, text="Препарат").pack(pady=(10, 0))
entry_product = tk.Entry(root)
entry_product.pack()

tk.Label(root, text="Упаковки").pack(pady=(10, 0))
entry_qty = tk.Entry(root)
entry_qty.pack()

tk.Label(root, text="Холод").pack(pady=(10, 0))
entry_cold = tk.Entry(root)
entry_cold.pack()

tk.Label(root, text="Сотрудник").pack(pady=(10, 0))
entry_employee = tk.Entry(root)
entry_employee.pack()
try:
    entry_employee.insert(0, getpass.getuser())
except Exception:
    pass

def refresh_history():
    lines = raschet.load_history()
    history_text.delete("1.0", "end")
    if lines:
        history_text.insert("1.0", "\n".join(lines) + "\n")
    else:
        history_text.insert("1.0", "История пуста")

def start():
    product = entry_product.get().strip()
    qty_str = entry_qty.get().strip()
    cold = entry_cold.get().strip()
    employee = entry_employee.get().strip()

    phrase = raschet.calculate(product, qty_str, cold, employee)
    result_label.config(text=phrase)
    refresh_history()

def clear_history():
    raschet.clear_history()
    refresh_history()

btn_frame = tk.Frame(root)
btn_frame.pack(pady=12)

tk.Button(btn_frame, text="Рассчитать", command=start).pack(side="left", padx=5)
tk.Button(btn_frame, text="Очистить", command=clear_history).pack(side="left", padx=5)

result_label = tk.Label(root, text="", font=("Arial", 12, "bold"))
result_label.pack()

tk.Label(root, text="История").pack(pady=(10, 0))
history_text = tk.Text(root, height=8, width=72)
history_text.pack()

refresh_history()
root.mainloop()