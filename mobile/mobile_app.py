import tkinter as tk
import getpass
import os
import sys
from datetime import datetime

try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(BASE_DIR, "istoriya_telefon.txt")
LOG_FILE = os.path.join(BASE_DIR, "zhurnal_telefon.log")

def read_version():
    p = os.path.join(BASE_DIR, "VERSION")
    if os.path.exists(p):
        with open(p, "r", encoding="utf-8") as f:
            return f.read().strip()
    return "v0.2.4_dev"

VERSION = read_version()
NAME = "Фармдистрибьютор «Серия»"
DESCRIPTION = "Фармдистрибьютору нужна отгрузка серии: препарат, сколько упаковок и нужен ли холод"

def resource_path(name):
    candidates = []
    if getattr(sys, "frozen", False):
        candidates.append(os.path.join(getattr(sys, "_MEIPASS", ""), name))
        candidates.append(os.path.join(os.path.dirname(sys.executable), name))
    candidates.append(os.path.join(BASE_DIR, name))
    for p in candidates:
        if os.path.exists(p):
            return p
    return None

root = tk.Tk()
root.title(NAME)
root.geometry("397x740")

icon_png = resource_path("icon.png")
_icon_img = None
if icon_png:
    try:
        _icon_img = tk.PhotoImage(file=icon_png)
        root.iconphoto(True, _icon_img)
    except Exception:
        _icon_img = None

header = tk.Frame(root)
header.pack(pady=(8, 0), padx=8, fill="x")
if _icon_img:
    il = tk.Label(header, image=_icon_img)
    il.image = _icon_img
    il.pack(side="left", padx=(0, 8))
tf = tk.Frame(header)
tf.pack(side="left", fill="x", expand=True)
tk.Label(tf, text=NAME, font=("Arial", 11, "bold")).pack(anchor="w")
tk.Label(tf, text=DESCRIPTION, font=("Arial", 8), wraplength=270, justify="left").pack(anchor="w")
tk.Label(tf, text=f"Версия: {VERSION}", font=("Arial", 8), fg="gray").pack(anchor="w")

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

def open_receive_window():
    win = tk.Toplevel(root)
    win.title("Приём с компьютера")
    win.geometry("420x520")

    state = {
        "start": False,
        "total": None,
        "chunks": {},
        "end": False,
        "done": False,
        "cap": None,
        "after_id": None,
        "last_data": None,
    }

    status_label = tk.Label(win, text="Ждём начало", font=("Arial", 12, "bold"))
    status_label.pack(pady=10)

    video_label = tk.Label(win)
    video_label.pack()

    manual_frame = tk.Frame(win)
    manual_frame.pack(pady=10)
    tk.Label(manual_frame, text="Ручной ввод payload:").pack()
    entry_payload = tk.Entry(manual_frame, width=50)
    entry_payload.pack()

    def finish_receive():
        if state["done"]:
            return
        state["done"] = True
        for i in range(1, state["total"] + 1):
            text = state["chunks"].get(i, "")
            if text.startswith("[INFO]") or text.startswith("[ERROR]"):
                with open(LOG_FILE, "a", encoding="utf-8") as f:
                    f.write(text + "\n")
            else:
                with open(HISTORY_FILE, "a", encoding="utf-8") as f:
                    f.write(text + "\n")
        refresh_history()
        status_label.config(text="Приём закончен")
        receive_status_label.config(text="Приём закончен")

    def update_status():
        if state["done"]:
            status_label.config(text="Приём закончен")
            return
        if state["total"] is None:
            status_label.config(text="Ждём начало")
            return
        missing = None
        for i in range(1, state["total"] + 1):
            if i not in state["chunks"]:
                missing = i
                break
        if missing is not None:
            status_label.config(text=f"Ждём кусок {missing}")
        elif not state["end"]:
            status_label.config(text="Ждём конец")
        else:
            finish_receive()

    def process_payload(data):
        if not data:
            return
        data = data.strip()
        if data.startswith("START|"):
            try:
                state["total"] = int(data.split("|", 1)[1])
                state["start"] = True
            except Exception:
                pass
        elif data.startswith("CHUNK|"):
            parts = data.split("|", 3)
            if len(parts) == 4:
                try:
                    idx = int(parts[1])
                    state["chunks"][idx] = parts[3]
                except Exception:
                    pass
        elif data == "END":
            state["end"] = True
        update_status()

    def process_manual():
        process_payload(entry_payload.get())
        entry_payload.delete(0, "end")

    tk.Button(manual_frame, text="Обработать", command=process_manual).pack(pady=5)

    def scan_frame():
        if not CV2_AVAILABLE:
            return
        if state["cap"] is None:
            return
        ok, frame = state["cap"].read()
        if ok:
            detector = cv2.QRCodeDetector()
            data, _, _ = detector.detectAndDecode(frame)
            if data:
                if data != state["last_data"]:
                    state["last_data"] = data
                    process_payload(data)
            try:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                from PIL import Image, ImageTk
                img = Image.fromarray(rgb)
                img = img.resize((320, 240))
                photo = ImageTk.PhotoImage(img)
                video_label.config(image=photo)
                video_label.image = photo
            except Exception:
                pass
        state["after_id"] = win.after(100, scan_frame)

    def start_camera():
        if not CV2_AVAILABLE:
            status_label.config(text="OpenCV не установлен. Используйте ручной ввод.")
            return
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            status_label.config(text="Камера не найдена. Используйте ручной ввод.")
            return
        state["cap"] = cap
        scan_frame()

    def stop_all():
        if state["after_id"] is not None:
            win.after_cancel(state["after_id"])
        if state["cap"] is not None:
            state["cap"].release()
        win.destroy()

    tk.Button(win, text="Включить камеру", command=start_camera).pack(pady=5)
    tk.Button(win, text="Закрыть", command=stop_all).pack(pady=5)

    win.protocol("WM_DELETE_WINDOW", stop_all)
    update_status()

btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)
tk.Button(btn_frame, text="Рассчитать", command=calculate).pack(side="left", padx=5)
tk.Button(btn_frame, text="Очистить", command=clear_history).pack(side="left", padx=5)
tk.Button(btn_frame, text="Принять с компьютера", command=open_receive_window).pack(side="left", padx=5)

result_label = tk.Label(root, text="", font=("Arial", 11, "bold"))
result_label.pack(pady=6)

receive_status_label = tk.Label(root, text="", font=("Arial", 10, "bold"))
receive_status_label.pack(pady=4)

tk.Label(root, text="История").pack()
history_text = tk.Text(root, height=12, width=40)
history_text.pack()

refresh_history()
root.mainloop()