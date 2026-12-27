import os, json, time, threading, subprocess, urllib.request, urllib.parse

# 1. DEEP LINK + AM START APP LAUNCHER (No Root / No Monkey)
APP_TARGETS = {
    "free fire": ("am", ["start", "-n", "com.dts.freefiremax/com.dts.freefireth.FFMainActivity"], "freefiremax://"),
    "freefire": ("am", ["start", "-n", "com.dts.freefiremax/com.dts.freefireth.FFMainActivity"], "freefiremax://"),
    "whatsapp": ("url", None, "whatsapp://"),
    "instagram": ("url", None, "instagram://"),
    "youtube": ("url", None, "vnd.youtube://"),
    "telegram": ("url", None, "tg://"),
    "chrome": ("url", None, "googlechrome://"),
    "camera": ("am", ["start", "-a", "android.media.action.IMAGE_CAPTURE"], None),
}

def smart_open_app(query):
    q = query.lower()
    for name, (mode, am_args, uri) in APP_TARGETS.items():
        if name in q:
            if mode == "url" and uri:
                subprocess.run(["termux-open-url", uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
                return f"{name.title()} khol raha hoon."
            elif mode == "am" and am_args:
                res = subprocess.run(["am"] + am_args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
                if res.returncode != 0 and uri:
                    subprocess.run(["termux-open-url", uri], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
                return f"{name.title()} khol raha hoon."
    return "Ye app list mein nahi mila, Rajababu."

# 2. BATTERY HEALTH & AUTO-SAVER ALERT (20% Low / 95%+ Full)
_battery_alert_state = {"low": False, "high": False}

def start_battery_monitor(speak_fn=None):
    def _watch():
        while True:
            try:
                out = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=10).stdout
                data = json.loads(out) if out.strip() else {}
                pct = data.get("percentage", 50)
                status = str(data.get("status", "")).upper()

                # Low battery alert (<= 20% and not charging)
                if pct <= 20 and "CHARGING" not in status and not _battery_alert_state["low"]:
                    _battery_alert_state["low"] = True
                    _battery_alert_state["high"] = False
                    msg = f"Alert Rajababu! Battery sirf {pct} percent bachi hai, charger laga lo."
                    subprocess.run(["termux-vibrate", "-d", "700"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
                    if speak_fn:
                        speak_fn(msg)

                # Full charge alert (>= 95% and charging)
                elif pct >= 95 and "CHARGING" in status and not _battery_alert_state["high"]:
                    _battery_alert_state["high"] = True
                    _battery_alert_state["low"] = False
                    msg = f"Battery {pct} percent charge ho gayi hai, ab charger nikal sakte ho."
                    subprocess.run(["termux-vibrate", "-d", "700"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=8)
                    if speak_fn:
                        speak_fn(msg)

                elif 25 < pct < 90:
                    _battery_alert_state["low"] = False
                    _battery_alert_state["high"] = False
            except Exception:
                pass
            time.sleep(120)  # Har 2 minute mein check

    threading.Thread(target=_watch, daemon=True).start()

# 3. MULTI-PERSONA MODE (JARVIS / DOST / GAMER)
PERSONAS = {
    "jarvis": "You are Arya in JARVIS mode. Reply in crisp, polite, smart Hinglish/English like an advanced sci-fi AI.",
    "dost": "You are Arya in Dost mode. Reply like a chill, loyal Indian friend in casual Hinglish.",
    "gamer": "You are Arya in Gamer mode. Keep replies ultra-short (1 line max), hyped, and quick so you don't distract during Free Fire.",
}

current_persona = "dost"

def set_persona(query):
    global current_persona
    q = query.lower()
    if "jarvis" in q:
        current_persona = "jarvis"
        return "JARVIS mode activated. Systems online, Rajababu."
    elif "gamer" in q:
        current_persona = "gamer"
        return "Gamer mode ON. Short replies, full focus."
    elif "dost" in q or "desi" in q or "normal" in q:
        current_persona = "dost"
        return "Dost mode ON. Batao bhai kya scene hai?"
    return f"Abhi {current_persona.upper()} mode active hai."

def get_persona_prompt():
    return PERSONAS.get(current_persona, PERSONAS["dost"])
