import json
import os
from datetime import datetime

HISTORY_FILE = "history.json"


def load_history():
    """Загружает историю из файла. Если файла нет — возвращает пустой словарь."""
    if not os.path.exists(HISTORY_FILE):
        return {}
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_history(user_id, user_msg, bot_msg):
    """Сохраняет пару сообщений в историю конкретного пользователя (по ID)."""
    data = load_history()
    key = str(user_id)  # ключ — ID пользователя, история разделяется
    data.setdefault(key, [])
    data[key].append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "user": user_msg,
        "bot": bot_msg,
    })
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_user_stats(user_id):
    """Возвращает статистику по пользователю: сколько сообщений отправлено."""
    data = load_history()
    key = str(user_id)
    return len(data.get(key, []))