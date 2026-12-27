import os, json, time, subprocess, urllib.request, urllib.parse
import arya_offline, arya_coder

TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
ALLOWED_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "").strip()

def _api(method, params=None):
    url = f"https://api.telegram.org/bot{TOKEN}/{method}"
    data = urllib.parse.urlencode(params or {}).encode("utf-8") if params else None
    req = urllib.request.Request(url, data=data)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))

def _send(chat_id, text):
    try:
        _api("sendMessage", {"chat_id": chat_id, "text": str(text)[:3900]})
    except Exception:
        pass

def main():
    if not TOKEN:
        print("[WARN] TELEGRAM_BOT_TOKEN set nahi hai. Pehle export TELEGRAM_BOT_TOKEN='...' karo.")
        return
    print("[OK] Arya Telegram Bot chal raha hai...")
    offset = 0
    while True:
        try:
            res = _api("getUpdates", {"timeout": 20, "offset": offset})
            for upd in res.get("result", []):
                offset = upd["update_id"] + 1
                msg = upd.get("message") or {}
                chat_id = str(msg.get("chat", {}).get("id", ""))
                text = (msg.get("text") or "").strip()
                if not text:
                    continue
                if ALLOWED_CHAT_ID and chat_id != ALLOWED_CHAT_ID:
                    continue

                if text == "/start" or text == "/help":
                    _send(chat_id, "Arya Remote Ready!\n/status - battery & time\n/code <task> - Auto-Coder run\n/backup - backup archive banao")
                elif text == "/status":
                    b = arya_offline.offline_reply("battery")
                    t = arya_offline.offline_reply("time")
                    _send(chat_id, f"{t}\n{b}")
                elif text.startswith("/code "):
                    task = text[6:].strip()
                    _send(chat_id, f"Auto-Coder start: {task}")
                    _send(chat_id, arya_coder.auto_code(task))
                elif text == "/backup":
                    out = subprocess.check_output(["bash", os.path.expanduser("~/arya_backup.sh")], text=True, timeout=30)
                    _send(chat_id, out)
                else:
                    ans = arya_offline.offline_reply(text)
                    _send(chat_id, ans or "Command samajh nahi aayi. /help bhejo.")
        except Exception:
            time.sleep(3)

if __name__ == "__main__":
    main()
