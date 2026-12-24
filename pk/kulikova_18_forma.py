import tkinter as tk
import getpass
import kulikova_18_raschet as raschet
import qrcode
from PIL import ImageTk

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

def open_transfer_window():
    records = raschet.get_records()
    total = len(records)

    sequence = [("start", "START|" + str(total))]
    for idx, rec in enumerate(records, 1):
        sequence.append(("chunk", idx, total, f"CHUNK|{idx}|{total}|{rec}"))
    sequence.append(("end", "END"))

    win = tk.Toplevel(root)
    win.title("Передача на телефон")
    win.geometry("380x420")

    qr_label = tk.Label(win)
    qr_label.pack(pady=15)

    caption = tk.Label(win, text="", font=("Arial", 12, "bold"))
    caption.pack()

    state = {"index": 0, "after_id": None}

    def show_next():
        if not win.winfo_exists():
            return
        item = sequence[state["index"]]
        kind = item[0]

        if kind == "start":
            payload = item[1]
            text = "Начало"
        elif kind == "chunk":
            _, idx, total_chunks, payload = item
            text = f"Кусок {idx} из {total_chunks}"
        else:
            payload = item[1]
            text = "Конец"

        qr = qrcode.QRCode(box_size=5, border=2)
        qr.add_data(payload)
        qr.make(fit=True)
        pil_img = qr.make_image(fill_color="black", back_color="white").get_image()
        photo = ImageTk.PhotoImage(pil_img)
        qr_label.config(image=photo)
        qr_label.image = photo

        caption.config(text=text)

        state["index"] = (state["index"] + 1) % len(sequence)
        state["after_id"] = win.after(2000, show_next)

    def stop_transfer():
        if state["after_id"] is not None:
            win.after_cancel(state["after_id"])
        win.destroy()

    tk.Button(win, text="Остановить передачу", command=stop_transfer).pack(pady=10)

    win.protocol("WM_DELETE_WINDOW", stop_transfer)
    show_next()

btn_frame = tk.Frame(root)
btn_frame.pack(pady=12)

tk.Button(btn_frame, text="Рассчитать", command=start).pack(side="left", padx=5)
tk.Button(btn_frame, text="Очистить", command=clear_history).pack(side="left", padx=5)
tk.Button(btn_frame, text="Передать на телефон", command=open_transfer_window).pack(side="left", padx=5)

result_label = tk.Label(root, text="", font=("Arial", 12, "bold"))
result_label.pack()

tk.Label(root, text="История").pack(pady=(10, 0))
history_text = tk.Text(root, height=8, width=72)
history_text.pack()

refresh_history()
root.mainloop()