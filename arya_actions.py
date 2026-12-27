import os, json, re, subprocess, urllib.parse
from datetime import datetime

REMINDERS_FILE = os.path.expanduser("~/.arya_reminders.json")

# --- 1. SYSTEM CONTROLS ---
def _run(cmd):
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=8).strip()
    except Exception:
        return ""

def handle_system_control(text):
    t = text.lower()

    # Torch / Flashlight
    if any(k in t for k in ["torch", "flashlight", "flash light", "light on", "light off"]):
        if any(k in t for k in ["off", "band", "close"]):
            subprocess.run(["termux-torch", "off"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Torch band kar di hai."
        subprocess.run(["termux-torch", "on"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "Torch on kar di hai."

    # Battery
    if any(k in t for k in ["battery", "charge", "charging"]):
        raw = _run(["termux-battery-status"])
        if raw:
            try:
                data = json.loads(raw)
                pct = data.get("percentage", "?")
                status = data.get("status", "")
                return f"Battery abhi {pct} percent hai ({status})."
            except Exception:
                pass
        return "Battery status read nahi ho paya. Termux:API check karein."

    # Volume
    if "volume" in t or "awaz" in t or "aawaz" in t:
        if any(k in t for k in ["mute", "band", "zero"]):
            subprocess.run(["termux-volume", "music", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Media volume mute kar diya hai."
        if any(k in t for k in ["full", "max", "100"]):
            subprocess.run(["termux-volume", "music", "15"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Media volume full kar diya hai."
        if any(k in t for k in ["badhao", "badha", "up", "tez", "zyada", "jyada"]):
            subprocess.run(["termux-volume", "music", "12"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Volume badha diya hai."
        if any(k in t for k in ["kam", "down", "low", "dheere", "dhire"]):
            subprocess.run(["termux-volume", "music", "5"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Volume kam kar diya hai."
        nums = re.findall(r"\d+", t)
        if nums:
            lvl = max(0, min(15, int(nums[0])))
            subprocess.run(["termux-volume", "music", str(lvl)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"Media volume {lvl} par set kar diya hai."

    # Brightness
    if "brightness" in t or "roshni" in t:
        if any(k in t for k in ["full", "max", "100", "high", "tez"]):
            subprocess.run(["termux-brightness", "255"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Brightness full kar di hai."
        if any(k in t for k in ["half", "medium", "50", "beech"]):
            subprocess.run(["termux-brightness", "128"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Brightness medium kar di hai."
        if any(k in t for k in ["low", "kam", "dim", "down"]):
            subprocess.run(["termux-brightness", "40"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Brightness kam kar di hai."

    return None

# --- 2. REMINDERS & MORNING BRIEFING ---
def _load_reminders():
    if os.path.exists(REMINDERS_FILE):
        try:
            with open(REMINDERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def _save_reminders(items):
    try:
        with open(REMINDERS_FILE, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def handle_reminders_and_briefing(text):
    t = text.lower()

    # Morning Briefing
    if any(k in t for k in ["good morning", "morning briefing", "aaj ka update", "briefing"]):
        now = datetime.now().strftime("%I:%M %p, %d %B")
        bat = handle_system_control("battery") or "Battery status unavailable."
        rems = _load_reminders()
        if rems:
            rem_text = f"Aapke {len(rems)} reminders pending hain: " + ", ".join(r["text"] for r in rems[-3:]) + "."
        else:
            rem_text = "Koi pending reminder nahi hai."
        return f"Good morning Rajababu! Abhi {now} ho rahe hain. {bat} {rem_text}"

    # Add reminder
    if "reminder" in t or "yaad dilana" in t or "yaad dila" in t:
        if any(k in t for k in ["batao", "show", "list", "kaun", "kitne"]):
            rems = _load_reminders()
            if not rems:
                return "Abhi koi reminder save nahi hai."
            return "Aapke reminders hain: " + "; ".join(r["text"] for r in rems[-5:])
        clean = t
        for w in ["reminder", "laga do", "lagao", "set karo", "yaad dilana", "yaad dila do", "arya", "hey"]:
            clean = clean.replace(w, "")
        clean = clean.strip() or text.strip()
        rems = _load_reminders()
        rems.append({"text": clean, "time": datetime.now().strftime("%Y-%m-%d %H:%M")})
        _save_reminders(rems)
        return f"Reminder save kar diya: {clean}"

    return None

# --- 3. WHATSAPP & CALL QUICK ACTIONS ---
def handle_comms(text):
    t = text.lower()
    digits = re.findall(r"\d{10,12}", t.replace(" ", ""))

    # Call
    if "call" in t and digits:
        num = digits[0]
        subprocess.run(
            ["am", "start", "-a", "android.intent.action.DIAL", "-d", f"tel:{num}"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        return f"{num} par call dialer khol diya hai."

    # WhatsApp
    if "whatsapp" in t:
        if digits:
            num = digits[0]
            if len(num) == 10:
                num = "91" + num
            msg = urllib.parse.quote("Hello")
            subprocess.run(["termux-open-url", f"https://wa.me/{num}?text={msg}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"WhatsApp par {num} ki chat khol di hai."
        subprocess.run(["am", "start", "-n", "com.whatsapp/.Main"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "WhatsApp open kar diya hai."

    return None

# --- MASTER DISPATCHER ---
def handle_all(text):
    for fn in (handle_system_control, handle_reminders_and_briefing, handle_comms):
        res = fn(text)
        if res:
            return res
    return None
