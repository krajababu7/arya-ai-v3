import os, json, time, threading, subprocess, urllib.request, urllib.parse, datetime

# 1. SMART APP LAUNCHER & GAMING MODE
APP_PACKAGES = {
    "free fire": "com.dts.freefiremax",
    "freefire": "com.dts.freefiremax",
    "whatsapp": "com.whatsapp",
    "instagram": "com.instagram.android",
    "youtube": "com.google.android.youtube",
    "chrome": "com.android.chrome",
    "telegram": "org.telegram.messenger",
    "camera": "com.android.camera",
}

def launch_app(query):
    q = query.lower()
    for name, pkg in APP_PACKAGES.items():
        if name in q:
            subprocess.run(["monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"{name.title()} khol raha hoon."
    return "Ye app list mein nahi mila, Rajababu."

def enable_gaming_mode():
    try:
        subprocess.run(["termux-brightness", "220"], timeout=5)
        subprocess.run(["termux-volume", "music", "12"], timeout=5)
        subprocess.run(["monkey", "-p", "com.dts.freefiremax", "-c", "android.intent.category.LAUNCHER", "1"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass
    return "Gaming mode ON! Brightness aur volume set karke Free Fire launch kar raha hoon."

# 2. SUPABASE EXPENSE SYNC
def sync_expense_supabase(amount, note="General"):
    url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_KEY", "")
    if not url or not key:
        return False
    try:
        payload = {"amount": amount, "note": note, "created_at": str(datetime.datetime.now())}
        req = urllib.request.Request(
            f"{url}/rest/v1/arya_expenses",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "apikey": key,
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
                "Prefer": "return=minimal"
            },
            method="POST"
        )
        urllib.request.urlopen(req, timeout=8)
        return True
    except Exception:
        return False

# 3. SMART REMINDERS (Voice + Vibration + Telegram)
def set_smart_reminder(minutes, message, speak_fn=None):
    def _remind():
        time.sleep(max(1, int(minutes)) * 60)
        text = f"Reminder Rajababu: {message}"
        try:
            subprocess.run(["termux-vibrate", "-d", "800"], timeout=5)
        except Exception:
            pass
        if speak_fn:
            speak_fn(text)
        tok = os.environ.get("ARYA_TG_TOKEN", "")
        cid = os.environ.get("ARYA_TG_CHAT_ID", "") or os.environ.get("TELEGRAM_CHAT_ID", "")
        if tok and cid:
            try:
                u = f"https://api.telegram.org/bot{tok}/sendMessage?chat_id={cid}&text={urllib.parse.quote(text)}"
                urllib.request.urlopen(u, timeout=8)
            except Exception:
                pass
    threading.Thread(target=_remind, daemon=True).start()
    return f"Theek hai, {minutes} minute baad yaad dila dunga: {message}"
