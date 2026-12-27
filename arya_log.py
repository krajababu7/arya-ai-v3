import os, json, time

LOG_FILE = os.path.expanduser("~/.arya_live_chat.json")

def push(role, text):
    try:
        items = []
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                items = json.load(f)
        items.append({"role": role, "text": str(text)[:220], "ts": time.strftime("%H:%M:%S")})
        items = items[-12:]
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False)
    except Exception:
        pass

def get_recent():
    try:
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return []
