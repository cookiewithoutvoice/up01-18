import os
import logging
from datetime import datetime
from rates import RATES

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HISTORY_FILE = os.path.join(BASE_DIR, "Куликова_18_история.txt")
LOG_FILE = os.path.join(BASE_DIR, "Куликова_18_журнал.log")

logger = logging.getLogger("farm_logger")
logger.setLevel(logging.INFO)
if not logger.handlers:
    handler = logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)

def inputAccepted(product, qty_str, cold):
    if not product:
        return "нет"
    try:
        qty = int(qty_str)
    except ValueError:
        return "нет"
    if qty <= 0:
        return "нет"
    if cold.lower() not in ("да", "нет"):
        return "нет"
    return "да"

def lineTotal(qty_int):
    return qty_int * RATES["Упаковка"]

def needCold(cold):
    return "да" if cold.lower() == "да" else "нет"

def addCold(total):
    return total + RATES["Холод"]

def _history_line(time_str, employee, product, qty, cold, phrase):
    parts = [time_str, employee, product, qty, cold]
    parts = [p for p in parts if p != ""]
    return ", ".join(parts) + f" — {phrase}"

def _log_line(level, time_str, employee, phrase):
    parts = [time_str, employee, phrase]
    parts = [p for p in parts if p != ""]
    return f"[{level}] " + ", ".join(parts)

def append_history(time_str, employee, product, qty, cold, phrase):
    line = _history_line(time_str, employee, product, qty, cold, phrase)
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return line

def write_info_log(time_str, employee, phrase):
    logger.info(_log_line("INFO", time_str, employee, phrase))

def write_error_log(time_str, employee, phrase):
    logger.error(_log_line("ERROR", time_str, employee, phrase))

def calculate(product, qty_str, cold, employee):
    time_str = datetime.now().strftime("%H:%M")

    if inputAccepted(product, qty_str, cold) == "нет":
        phrase = "Ввод не принят"
        append_history(time_str, employee, product, qty_str, cold, phrase)
        write_error_log(time_str, employee, phrase)
        return phrase

    qty_int = int(qty_str)
    total = lineTotal(qty_int)
    if needCold(cold) == "да":
        total = addCold(total)

    phrase = f"Отгрузка серии: {total}"
    append_history(time_str, employee, product, qty_str, cold, phrase)
    write_info_log(time_str, employee, phrase)
    return phrase

def load_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        return [ln.rstrip("\n") for ln in f if ln.strip()]

def clear_history():
    with open(HISTORY_FILE, "w", encoding="utf-8"):
        pass
    logger.info("[INFO] Очистка истории")

def get_records():
    records = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            for ln in f:
                ln = ln.rstrip("\n")
                if ln.strip():
                    records.append(ln)
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            for ln in f:
                ln = ln.rstrip("\n")
                if ln.strip():
                    records.append(ln)
    return records