import os
import re
import json
import time
import threading
import subprocess
from datetime import datetime

NOTES_FILE = os.path.expanduser("~/arya_notes.txt")
LLAMA_BIN = os.path.expanduser("~/llama.cpp/build/bin/llama-cli")
MODEL_PATH = os.path.expanduser("~/models/qwen2.5-0.5b.gguf")

def run_cmd(cmd, timeout=10):
    try:
        return subprocess.check_output(cmd, stderr=subprocess.DEVNULL, text=True, timeout=timeout).strip()
    except Exception:
        return ""

def speak_offline(text):
    subprocess.run(["termux-tts-speak", str(text)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def wake_lock(on=True):
    subprocess.run(["termux-wake-lock" if on else "termux-wake-unlock"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def ask_local_llm(user_text):
    if not (os.path.exists(LLAMA_BIN) and os.path.exists(MODEL_PATH)):
        return "Offline model nahi mila. Pehle qwen2.5-0.5b.gguf check karein."
    try:
        prompt = f"You are Arya, a concise voice assistant. Reply in 1 short sentence in Hinglish. User: {user_text}\nArya:"
        out = subprocess.check_output(
            [LLAMA_BIN, "-m", MODEL_PATH, "-p", prompt, "-n", "48", "--no-display-prompt", "-s", "42"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=30
        )
        reply = out.strip().split("\n")[0].strip()
        return reply if reply else "Offline mode mein samajh nahi aaya, dobara bolein."
    except Exception:
        return "Internet nahi hai aur offline model abhi busy hai."

def _reminder_worker(seconds, msg):
    time.sleep(seconds)
    subprocess.run([
        "termux-notification",
        "--title", "Arya Reminder",
        "--content", msg,
        "--priority", "high"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    speak_offline(f"Reminder: {msg}")

def handle_extra_command(user_text):
    """
    Agar koi naya offline feature match ho to uska jawab return karega.
    Nahi to None return karega taaki normal Arya (Gemini/phone control) chale.
    """
    t = user_text.lower().strip()

    # 1. App Launcher & Gaming Mode
    apps = {
        "whatsapp": "com.whatsapp",
        "youtube": "com.google.android.youtube",
        "camera": "android.media.action.IMAGE_CAPTURE",
        "settings": "com.android.settings",
        "chrome": "com.android.chrome",
        "telegram": "org.telegram.messenger",
        "instagram": "com.instagram.android",
        "free fire": "com.dts.freefiremax",
    }
    if any(w in t for w in ["kholo", "open", "launch", "chalu"]):
        if "gaming mode" in t:
            subprocess.run(["termux-volume", "music", "15"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["monkey", "-p", "com.dts.freefiremax", "-c", "android.intent.category.LAUNCHER", "1"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return "Gaming mode on! Volume full aur Free Fire MAX launch kar diya."
        for name, pkg in apps.items():
            if name in t:
                if name == "camera":
                    subprocess.run(["am", "start", "-a", pkg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    subprocess.run(["monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1"],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"{name.title()} khol diya."

    # 2. Notifications Reader
    if any(w in t for w in ["notification", "message padho", "messages padho", "koi message"]):
        raw = run_cmd(["termux-notification-list"], timeout=8)
        if not raw:
            return "Abhi koi nayi notification nahi hai ya Termux:API permission check karein."
        try:
            items = json.loads(raw)
            if not items:
                return "Koi notification nahi mili."
            top = items[:3]
            lines = [f"{i.get('title','App')}: {i.get('content','')[:60]}" for i in top]
            return "Latest notifications: " + " | ".join(lines)
        except Exception:
            return "Notifications padhne mein dikkat aayi."

    # 3. Offline Reminders / Timer (e.g., "5 minute baad paani peena yaad dila dena")
    m_min = re.search(r"(\d+)\s*(minute|min|second|sec|ghante|hour)", t)
    if m_min and any(w in t for w in ["yaad", "reminder", "alarm", "timer", "baad"]):
        num = int(m_min.group(1))
        unit = m_min.group(2)
        secs = num if "sec" in unit else num * 60 if "min" in unit else num * 3600
        msg = user_text
        threading.Thread(target=_reminder_worker, args=(secs, msg), daemon=True).start()
        return f"Theek hai, {num} {unit} baad reminder de dungi."

    # 4. Clipboard
    if "clipboard" in t:
        if any(w in t for w in ["kya hai", "padho", "read", "show"]):
            clip = run_cmd(["termux-clipboard-get"])
            return f"Clipboard mein hai: {clip}" if clip else "Clipboard khali hai."
        if any(w in t for w in ["copy", "save"]):
            txt = re.sub(r".*(copy|save)\s*", "", user_text, flags=re.I).strip()
            if txt:
                subprocess.run(["termux-clipboard-set", txt], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return "Clipboard mein copy kar diya."

    # 5. Quick Notes
    if any(w in t for w in ["note likho", "note save", "likh lo", "save karo"]):
        note = re.sub(r".*(note likho|note save|likh lo|save karo)\s*", "", user_text, flags=re.I).strip()
        if note:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M")
            with open(NOTES_FILE, "a", encoding="utf-8") as f:
                f.write(f"[{ts}] {note}\n")
            return f"Note save kar liya: {note}"
    if any(w in t for w in ["notes dikhao", "note padho", "mera note"]):
        if not os.path.exists(NOTES_FILE):
            return "Abhi koi note save nahi hai."
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            last = f.readlines()[-3:]
        return "Aakhiri notes: " + " | ".join(x.strip() for x in last)

    # 6. Wake Lock
    if "wake lock on" in t or "background mode on" in t:
        wake_lock(True)
        return "Wake lock on kar diya, ab screen off hone par bhi Arya band nahi hogi."
    if "wake lock off" in t or "background mode off" in t:
        wake_lock(False)
        return "Wake lock off kar diya."

    return None

# ==========================================================
# EXTRA UPGRADES: Health, Call/SMS, Recorder, Math/Units
# ==========================================================

REC_DIR = os.path.expanduser("~/recordings")
os.makedirs(REC_DIR, exist_ok=True)

_old_handle_extra_command = handle_extra_command

def _get_phone_health():
    # Battery
    bat_raw = run_cmd(["termux-battery-status"], timeout=5)
    bat_info = "Battery status unavailable"
    if bat_raw:
        try:
            b = json.loads(bat_raw)
            bat_info = f"Battery {b.get('percentage', '?')}% ({b.get('status', 'unknown')})"
        except Exception:
            pass

    # Storage
    df_out = run_cmd(["df", "-h", os.path.expanduser("~")], timeout=5)
    storage_info = "Storage unavailable"
    lines = df_out.splitlines()
    if len(lines) >= 2:
        parts = lines[1].split()
        if len(parts) >= 4:
            storage_info = f"Storage {parts[3]} free (total {parts[1]})"

    # RAM
    ram_info = "RAM unavailable"
    if os.path.exists("/proc/meminfo"):
        try:
            mem = {}
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    k, v = line.split(":", 1)
                    mem[k.strip()] = int(v.strip().split()[0])
            free_gb = mem.get("MemAvailable", 0) / (1024 * 1024)
            total_gb = mem.get("MemTotal", 0) / (1024 * 1024)
            ram_info = f"RAM {free_gb:.1f} GB free / {total_gb:.1f} GB"
        except Exception:
            pass

    return f"Phone Status: {bat_info} | {storage_info} | {ram_info}"

def _quick_math(t):
    # Percentage: e.g. "1500 ka 18 percent"
    m_pct = re.search(r"(\d+(?:\.\d+)?)\s*(?:ka|of)\s*(\d+(?:\.\d+)?)\s*(?:percent|%)", t)
    if m_pct:
        base, pct = float(m_pct.group(1)), float(m_pct.group(2))
        ans = (base * pct) / 100.0
        return f"{base:g} ka {pct:g}% hota hai {ans:g}"

    # Unit conversions
    m_km = re.search(r"(\d+(?:\.\d+)?)\s*(?:km|kilometer).*?(?:mile)", t)
    if m_km:
        val = float(m_km.group(1))
        return f"{val:g} km barabar hai {val * 0.621371:.2f} miles"

    m_mi = re.search(r"(\d+(?:\.\d+)?)\s*mile.*?(?:km|kilometer)", t)
    if m_mi:
        val = float(m_mi.group(1))
        return f"{val:g} miles barabar hai {val * 1.60934:.2f} km"

    m_kg = re.search(r"(\d+(?:\.\d+)?)\s*(?:kg|kilo).*?(?:pound|lb)", t)
    if m_kg:
        val = float(m_kg.group(1))
        return f"{val:g} kg barabar hai {val * 2.20462:.2f} pounds"

    # Safe basic arithmetic (e.g. "25 * 4", "100 + 50")
    m_expr = re.search(r"(\d+(?:\.\d+)?(?:\s*[\+\-\*\/]\s*\d+(?:\.\d+)?)+)", t)
    if m_expr:
        expr = m_expr.group(1)
        try:
            if re.fullmatch(r"[\d\.\s\+\-\*\/]+", expr):
                res = eval(expr, {"__builtins__": {}}, {})
                return f"{expr} = {res:g}"
        except Exception:
            pass
    return None

def handle_extra_command(user_text):
    t = user_text.lower().strip()

    # 1. System & Phone Health Monitor
    if any(w in t for w in ["phone ka status", "system status", "ram kitna", "storage kitna", "health check", "phone status"]):
        return _get_phone_health()

    # 2. Voice Recorder
    if any(w in t for w in ["recording shuru", "record start", "voice record"]):
        fname = os.path.join(REC_DIR, f"arya_{datetime.now().strftime('%Y%m%d_%H%M%S')}.m4a")
        subprocess.run(["termux-microphone-record", "-f", fname], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"Recording shuru kar di hai. File save hogi: {os.path.basename(fname)}"
    if any(w in t for w in ["recording band", "record stop", "stop recording"]):
        subprocess.run(["termux-microphone-record", "-q"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "Recording band karke save kar di hai."

    # 3. Call & SMS Control (Direct number ya simple command)
    m_call = re.search(r"(\+?\d{10,13})", t)
    if m_call and any(w in t for w in ["call", "phone lagao", "dial"]):
        num = m_call.group(1)
        subprocess.run(["termux-telephony-call", num], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"{num} par call laga rahi hoon."

    if "sms bhejo" in t or "send sms" in t:
        m_sms = re.search(r"(\+?\d{10,13})\s+(.+)", user_text)
        if m_sms:
            num, msg = m_sms.group(1), m_sms.group(2).strip()
            subprocess.run(["termux-sms-send", "-n", num, msg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"{num} ko SMS bhej diya."
        return "SMS bhejne ke liye number aur message dono bolein, jaise: sms bhejo 9876543210 Hello."

    # 4. Offline Math & Unit Converter
    math_ans = _quick_math(t)
    if math_ans:
        return math_ans

    # Purane features (App Launcher, Notifications, Reminders, Clipboard, Notes, Wake Lock)
    return _old_handle_extra_command(user_text)

# ==========================================================
# PRO UPGRADES: Music, Briefing, Contacts, Wi-Fi/GPS/Device
# ==========================================================

CONTACTS_CACHE = os.path.expanduser("~/contacts_cache.json")
MUSIC_DIR = os.path.expanduser("~/storage/shared/Music")

_prev_handle_extra_command = handle_extra_command

def _sync_contacts():
    raw = run_cmd(["termux-contact-list"], timeout=12)
    if not raw:
        return "Contacts load nahi hue. Termux:API ko Contacts permission allow karein."
    try:
        items = json.loads(raw)
        with open(CONTACTS_CACHE, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False)
        return f"Total {len(items)} contacts offline cache mein save ho gaye."
    except Exception:
        return "Contacts cache karne mein dikkat aayi."

def _find_contact_number(query_name):
    if not os.path.exists(CONTACTS_CACHE):
        _sync_contacts()
    if not os.path.exists(CONTACTS_CACHE):
        return None, None
    try:
        with open(CONTACTS_CACHE, "r", encoding="utf-8") as f:
            contacts = json.load(f)
        q = query_name.lower().strip()
        for c in contacts:
            name = str(c.get("name", "")).strip()
            if q and q in name.lower():
                num = str(c.get("number", "")).replace(" ", "")
                return name, num
    except Exception:
        pass
    return None, None

def _morning_briefing():
    now = datetime.now().strftime("%A, %d %B %Y, %I:%M %p")
    health = _get_phone_health()
    notes_msg = "Koi note save nahi hai."
    if os.path.exists(NOTES_FILE):
        try:
            with open(NOTES_FILE, "r", encoding="utf-8") as f:
                last = [x.strip() for x in f.readlines()[-2:] if x.strip()]
            if last:
                notes_msg = "Aakhiri notes: " + " | ".join(last)
        except Exception:
            pass
    return f"Good morning! Aaj hai {now}. {health}. {notes_msg}"

def handle_extra_command(user_text):
    t = user_text.lower().strip()

    # 1. Offline Music & Media Controller
    if any(w in t for w in ["gaana bajao", "play music", "music chalao"]):
        if os.path.isdir(MUSIC_DIR):
            files = [f for f in os.listdir(MUSIC_DIR) if f.lower().endswith((".mp3", ".m4a", ".wav"))]
            if files:
                path = os.path.join(MUSIC_DIR, files[0])
                subprocess.run(["termux-media-player", "play", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Music chala rahi hoon: {files[0]}"
        return "Music folder mein koi audio file nahi mili. Pehle termux-setup-storage aur ~/storage/shared/Music check karein."
    if any(w in t for w in ["gaana roko", "pause music", "music pause", "gaana band"]):
        subprocess.run(["termux-media-player", "stop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "Music rok diya."
    if any(w in t for w in ["volume half", "aadha volume"]):
        subprocess.run(["termux-volume", "music", "8"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "Music volume half kar diya."

    # 2. Smart Morning Briefing Mode
    if any(w in t for w in ["good morning", "morning briefing", "aaj ka briefing", "subah ka update"]):
        return _morning_briefing()

    # 3. Contacts Sync & Name-based Call
    if any(w in t for w in ["contacts sync", "contact update", "contacts save"]):
        return _sync_contacts()

    if any(w in t for w in ["ko call", "call lagao", "phone lagao"]) and not re.search(r"\d{10,13}", t):
        name_part = re.sub(r"(ko call lagao|ko call karo|ko call|call lagao|phone lagao|ko phone)", "", t).strip()
        if name_part:
            name, num = _find_contact_number(name_part)
            if num:
                subprocess.run(["termux-telephony-call", num], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"{name} ({num}) ko call laga rahi hoon."
            return f"Contact '{name_part}' nahi mila. Pehle 'contacts sync' bol kar list save karein."

    # 4. Wi-Fi, Location, Brightness & Vibration
    if any(w in t for w in ["wifi status", "wi-fi status", "wifi info"]):
        raw = run_cmd(["termux-wifi-connectioninfo"], timeout=5)
        if not raw:
            return "Wi-Fi info nahi mil paayi."
        try:
            info = json.loads(raw)
            ssid = info.get("ssid", "Unknown")
            ip = info.get("ip", "N/A")
            rssi = info.get("rssi", "N/A")
            return f"Wi-Fi: {ssid} | IP: {ip} | Signal: {rssi} dBm"
        except Exception:
            return "Wi-Fi info padhne mein dikkat aayi."

    if any(w in t for w in ["main kahan hoon", "meri location", "gps location"]):
        raw = run_cmd(["termux-location", "-p", "network"], timeout=10)
        if not raw:
            return "Location nahi mil paayi. GPS/Location ON aur Termux:API permission check karein."
        try:
            loc = json.loads(raw)
            return f"Location: Latitude {loc.get('latitude')}, Longitude {loc.get('longitude')}"
        except Exception:
            return "Location padhne mein dikkat aayi."

    if "vibrate" in t:
        subprocess.run(["termux-vibrate", "-d", "400"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "Phone vibrate kar diya."

    m_br = re.search(r"brightness\s*(\d{1,3})", t)
    if m_br:
        val = max(0, min(255, int(m_br.group(1))))
        subprocess.run(["termux-brightness", str(val)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"Brightness {val} par set kar di."

    return _prev_handle_extra_command(user_text)

# ==========================================================
# FINAL UPGRADES: File Finder, Cleaner, Battery Alert,
#                 Scene Modes (Study/Night/SOS), Dictionary
# ==========================================================

SHARED_DIR = os.path.expanduser("~/storage/shared")
SOS_NUMBER = ""  # Apna emergency number yahan daal sakte hain, e.g. "+919876543210"
DICT_FILE = os.path.expanduser("~/arya_dict.json")

_base_handle_extra_command = handle_extra_command

# Default offline mini dictionary banayein agar nahi hai
if not os.path.exists(DICT_FILE):
    _default_dict = {
        "hello": "namaste / hi",
        "water": "paani",
        "time": "samay / waqt",
        "help": "madad",
        "friend": "dost",
        "tomorrow": "kal (aane wala)",
        "yesterday": "kal (beeta hua)",
        "morning": "subah",
        "night": "raat",
        "fast": "tez",
        "slow": "dheema",
        "battery": "urja / battery",
        "offline": "bina internet ke",
        "important": "zaroori",
    }
    try:
        with open(DICT_FILE, "w", encoding="utf-8") as f:
            json.dump(_default_dict, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def _find_files(keyword):
    if not os.path.isdir(SHARED_DIR):
        return "Shared storage access nahi mila. Pehle 'termux-setup-storage' chalayein."
    matches = []
    kw = keyword.lower().strip()
    for root, dirs, files in os.walk(SHARED_DIR):
        # Skip heavy Android/data folders
        dirs[:] = [d for d in dirs if d not in ("Android", ".thumbnails")]
        for fn in files:
            if kw in fn.lower():
                matches.append(os.path.join(root, fn))
                if len(matches) >= 5:
                    break
        if len(matches) >= 5:
            break
    if not matches:
        return f"'{keyword}' naam ki koi file nahi mili."
    return "Mili hui files: " + " | ".join(os.path.basename(m) for m in matches)

def _clean_temp():
    removed = 0
    for folder in [os.path.expanduser("~/.cache"), os.path.expanduser("~/tmp")]:
        if os.path.isdir(folder):
            for root, _, files in os.walk(folder):
                for fn in files:
                    try:
                        os.remove(os.path.join(root, fn))
                        removed += 1
                    except Exception:
                        pass
    return f"Temp clean ho gaya. {removed} files hatai gayi."

def _battery_alert_worker():
    alerted_low = False
    alerted_full = False
    while True:
        raw = run_cmd(["termux-battery-status"], timeout=5)
        if raw:
            try:
                b = json.loads(raw)
                pct = int(b.get("percentage", 50))
                status = str(b.get("status", "")).upper()
                if pct <= 20 and "CHARGING" not in status and not alerted_low:
                    speak_offline(f"Battery low hai, sirf {pct} percent bachi hai. Charger laga lein.")
                    alerted_low = True
                    alerted_full = False
                elif pct >= 99 and "CHARGING" in status and not alerted_full:
                    speak_offline("Battery full ho gayi hai. Charger nikal sakte hain.")
                    alerted_full = True
                    alerted_low = False
                elif 25 < pct < 95:
                    alerted_low = False
                    alerted_full = False
            except Exception:
                pass
        time.sleep(180)  # Har 3 minute mein check

_bat_thread_started = False

def handle_extra_command(user_text):
    global _bat_thread_started
    t = user_text.lower().strip()

    # 1. File Finder & Temp Cleaner
    m_find = re.search(r"(?:file dhoondho|find file|dhoondho)\s+(.+)", t)
    if m_find:
        kw = m_find.group(1).strip()
        return _find_files(kw)
    if any(w in t for w in ["cache clean", "temp clean", "junk clean", "storage clean"]):
        return _clean_temp()

    # 2. Battery Alert Daemon
    if any(w in t for w in ["battery alert on", "battery guard on", "charging alert on"]):
        if not _bat_thread_started:
            threading.Thread(target=_battery_alert_worker, daemon=True).start()
            _bat_thread_started = True
        return "Battery alert daemon chalu kar diya. 20% par low aur 99% par full alert milega."

    # 3. Scene Modes (Study / Night / SOS)
    if "study mode" in t:
        subprocess.run(["termux-volume", "music", "4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-brightness", "80"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wake_lock(True)
        return "Study mode on! Volume kam, brightness 80, aur wake lock on kar diya."

    if "night mode" in t or "sleep mode" in t:
        subprocess.run(["termux-volume", "music", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-brightness", "10"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-media-player", "stop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wake_lock(False)
        return "Night mode on. Good night, aaram se so jaiye."

    if any(w in t for w in ["sos alert", "emergency sos", "help me arya"]):
        subprocess.run(["termux-vibrate", "-d", "1500"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        loc_raw = run_cmd(["termux-location", "-p", "network"], timeout=10)
        loc_msg = "Location unavailable"
        if loc_raw:
            try:
                loc = json.loads(loc_raw)
                loc_msg = f"https://maps.google.com/?q={loc.get('latitude')},{loc.get('longitude')}"
            except Exception:
                pass
        if SOS_NUMBER:
            subprocess.run(["termux-sms-send", "-n", SOS_NUMBER, f"EMERGENCY SOS! Meri location: {loc_msg}"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"SOS alert bhej diya gaya {SOS_NUMBER} par. Location: {loc_msg}"
        return f"SOS trigger hua! Location: {loc_msg}. Auto-SMS ke liye ~/arya_extras.py mein SOS_NUMBER set karein."

    # 4. Offline Mini Dictionary
    m_dict = re.search(r"(?:meaning of|ka matlab|matlab batao)\s+([a-zA-Z]+)", t)
    if m_dict:
        word = m_dict.group(1).lower()
        try:
            with open(DICT_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            if word in d:
                return f"'{word}' ka matlab: {d[word]}"
            return f"'{word}' offline dictionary mein nahi mila."
        except Exception:
            return "Dictionary padhne mein dikkat aayi."

    return _base_handle_extra_command(user_text)

# ==========================================================
# FINAL UPGRADES: File Finder, Cleaner, Battery Alert,
#                 Scene Modes (Study/Night/SOS), Dictionary
# ==========================================================

SHARED_DIR = os.path.expanduser("~/storage/shared")
SOS_NUMBER = ""  # Apna emergency number yahan daal sakte hain, e.g. "+919876543210"
DICT_FILE = os.path.expanduser("~/arya_dict.json")

_base_handle_extra_command = handle_extra_command

# Default offline mini dictionary banayein agar nahi hai
if not os.path.exists(DICT_FILE):
    _default_dict = {
        "hello": "namaste / hi",
        "water": "paani",
        "time": "samay / waqt",
        "help": "madad",
        "friend": "dost",
        "tomorrow": "kal (aane wala)",
        "yesterday": "kal (beeta hua)",
        "morning": "subah",
        "night": "raat",
        "fast": "tez",
        "slow": "dheema",
        "battery": "urja / battery",
        "offline": "bina internet ke",
        "important": "zaroori",
    }
    try:
        with open(DICT_FILE, "w", encoding="utf-8") as f:
            json.dump(_default_dict, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def _find_files(keyword):
    if not os.path.isdir(SHARED_DIR):
        return "Shared storage access nahi mila. Pehle 'termux-setup-storage' chalayein."
    matches = []
    kw = keyword.lower().strip()
    for root, dirs, files in os.walk(SHARED_DIR):
        # Skip heavy Android/data folders
        dirs[:] = [d for d in dirs if d not in ("Android", ".thumbnails")]
        for fn in files:
            if kw in fn.lower():
                matches.append(os.path.join(root, fn))
                if len(matches) >= 5:
                    break
        if len(matches) >= 5:
            break
    if not matches:
        return f"'{keyword}' naam ki koi file nahi mili."
    return "Mili hui files: " + " | ".join(os.path.basename(m) for m in matches)

def _clean_temp():
    removed = 0
    for folder in [os.path.expanduser("~/.cache"), os.path.expanduser("~/tmp")]:
        if os.path.isdir(folder):
            for root, _, files in os.walk(folder):
                for fn in files:
                    try:
                        os.remove(os.path.join(root, fn))
                        removed += 1
                    except Exception:
                        pass
    return f"Temp clean ho gaya. {removed} files hatai gayi."

def _battery_alert_worker():
    alerted_low = False
    alerted_full = False
    while True:
        raw = run_cmd(["termux-battery-status"], timeout=5)
        if raw:
            try:
                b = json.loads(raw)
                pct = int(b.get("percentage", 50))
                status = str(b.get("status", "")).upper()
                if pct <= 20 and "CHARGING" not in status and not alerted_low:
                    speak_offline(f"Battery low hai, sirf {pct} percent bachi hai. Charger laga lein.")
                    alerted_low = True
                    alerted_full = False
                elif pct >= 99 and "CHARGING" in status and not alerted_full:
                    speak_offline("Battery full ho gayi hai. Charger nikal sakte hain.")
                    alerted_full = True
                    alerted_low = False
                elif 25 < pct < 95:
                    alerted_low = False
                    alerted_full = False
            except Exception:
                pass
        time.sleep(180)  # Har 3 minute mein check

_bat_thread_started = False

def handle_extra_command(user_text):
    global _bat_thread_started
    t = user_text.lower().strip()

    # 1. File Finder & Temp Cleaner
    m_find = re.search(r"(?:file dhoondho|find file|dhoondho)\s+(.+)", t)
    if m_find:
        kw = m_find.group(1).strip()
        return _find_files(kw)
    if any(w in t for w in ["cache clean", "temp clean", "junk clean", "storage clean"]):
        return _clean_temp()

    # 2. Battery Alert Daemon
    if any(w in t for w in ["battery alert on", "battery guard on", "charging alert on"]):
        if not _bat_thread_started:
            threading.Thread(target=_battery_alert_worker, daemon=True).start()
            _bat_thread_started = True
        return "Battery alert daemon chalu kar diya. 20% par low aur 99% par full alert milega."

    # 3. Scene Modes (Study / Night / SOS)
    if "study mode" in t:
        subprocess.run(["termux-volume", "music", "4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-brightness", "80"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wake_lock(True)
        return "Study mode on! Volume kam, brightness 80, aur wake lock on kar diya."

    if "night mode" in t or "sleep mode" in t:
        subprocess.run(["termux-volume", "music", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-brightness", "10"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-media-player", "stop"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wake_lock(False)
        return "Night mode on. Good night, aaram se so jaiye."

    if any(w in t for w in ["sos alert", "emergency sos", "help me arya"]):
        subprocess.run(["termux-vibrate", "-d", "1500"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        loc_raw = run_cmd(["termux-location", "-p", "network"], timeout=10)
        loc_msg = "Location unavailable"
        if loc_raw:
            try:
                loc = json.loads(loc_raw)
                loc_msg = f"https://maps.google.com/?q={loc.get('latitude')},{loc.get('longitude')}"
            except Exception:
                pass
        if SOS_NUMBER:
            subprocess.run(["termux-sms-send", "-n", SOS_NUMBER, f"EMERGENCY SOS! Meri location: {loc_msg}"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"SOS alert bhej diya gaya {SOS_NUMBER} par. Location: {loc_msg}"
        return f"SOS trigger hua! Location: {loc_msg}. Auto-SMS ke liye ~/arya_extras.py mein SOS_NUMBER set karein."

    # 4. Offline Mini Dictionary
    m_dict = re.search(r"(?:meaning of|ka matlab|matlab batao)\s+([a-zA-Z]+)", t)
    if m_dict:
        word = m_dict.group(1).lower()
        try:
            with open(DICT_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
            if word in d:
                return f"'{word}' ka matlab: {d[word]}"
            return f"'{word}' offline dictionary mein nahi mila."
        except Exception:
            return "Dictionary padhne mein dikkat aayi."

    return _base_handle_extra_command(user_text)

# ==========================================================
# ULTIMATE UPGRADES: Habits, History, Voice Macros, OCR
# ==========================================================

HABITS_FILE = os.path.expanduser("~/arya_habits.json")
HISTORY_FILE = os.path.expanduser("~/arya_history.txt")
OCR_PHOTO = os.path.expanduser("~/arya_ocr.jpg")

_prev2_handle_extra_command = handle_extra_command

def _log_history(cmd, reply):
    try:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] CMD: {cmd} -> {str(reply)[:80]}\n")
    except Exception:
        pass

def _update_habit(name):
    today = datetime.now().strftime("%Y-%m-%d")
    data = {}
    if os.path.exists(HABITS_FILE):
        try:
            with open(HABITS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
    entry = data.get(name, {"count": 0, "last_date": ""})
    if entry.get("last_date") == today:
        return f"'{name}' aaj pehle hi mark ho chuka hai. Total streak/count: {entry['count']}"
    entry["count"] = entry.get("count", 0) + 1
    entry["last_date"] = today
    data[name] = entry
    try:
        with open(HABITS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
    return f"Badhiya! '{name}' aaj ke liye complete mark ho gaya. Total count: {entry['count']}"

def _show_habits():
    if not os.path.exists(HABITS_FILE):
        return "Abhi koi habit track nahi hui hai. Boliye: 'workout done' ya 'paani pee liya'."
    try:
        with open(HABITS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not data:
            return "Habit list khali hai."
        parts = [f"{k}: {v.get('count',0)} din (last: {v.get('last_date','')})" for k, v in data.items()]
        return "Habit Progress: " + " | ".join(parts)
    except Exception:
        return "Habit data padhne mein dikkat aayi."

def _camera_ocr():
    # Check tesseract
    tess = run_cmd(["which", "tesseract"], timeout=5)
    if not tess:
        return "Offline OCR ke liye pehle Termux mein chalayein: pkg install tesseract -y"
    subprocess.run(["termux-camera-photo", "-c", "0", OCR_PHOTO], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(OCR_PHOTO):
        return "Photo click nahi ho paayi. Termux:API ko Camera permission allow karein."
    text = run_cmd(["tesseract", OCR_PHOTO, "stdout"], timeout=20)
    if not text:
        return "Photo mein koi saaf text nahi mila."
    return "Photo mein likha hai: " + text.replace("\n", " ")[:300]

def handle_extra_command(user_text):
    t = user_text.lower().strip()
    reply = None

    # 1. Command History
    if any(w in t for w in ["aakhiri command", "command history", "last commands", "history dikhao"]):
        if not os.path.exists(HISTORY_FILE):
            reply = "Abhi koi command history save nahi hai."
        else:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                last = [x.strip() for x in f.readlines()[-5:] if x.strip()]
            reply = "Aakhiri commands: " + " || ".join(last) if last else "History khali hai."

    # 2. Daily Habit Tracker
    elif any(w in t for w in ["workout done", "exercise done"]):
        reply = _update_habit("workout")
    elif any(w in t for w in ["paani pee liya", "water done"]):
        reply = _update_habit("paani")
    elif any(w in t for w in ["padhai done", "study done"]):
        reply = _update_habit("padhai")
    elif any(w in t for w in ["habit progress", "aaj ka progress", "habits dikhao"]):
        reply = _show_habits()

    # 3. Custom Voice Macros (1 command = multiple actions)
    elif any(w in t for w in ["game khelna hai", "gaming ready"]):
        subprocess.run(["termux-volume", "music", "15"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-brightness", "255"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wake_lock(True)
        subprocess.run(["monkey", "-p", "com.dts.freefiremax", "-c", "android.intent.category.LAUNCHER", "1"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        bat = _get_phone_health()
        reply = f"Gaming macro ON! Volume full, brightness max, Free Fire MAX launch kar diya. {bat}"

    elif any(w in t for w in ["bahar ja raha hoon", "outdoor mode"]):
        subprocess.run(["termux-volume", "music", "15"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-brightness", "220"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        wake_lock(False)
        reply = "Outdoor mode ON! Volume aur brightness high kar di, wake lock off. Apna dhyan rakhna!"

    # 4. Offline Camera OCR Reader
    elif any(w in t for w in ["photo padho", "camera se padho", "ocr read", "text padho"]):
        reply = _camera_ocr()

    # 5. Otherwise check previous handlers
    else:
        reply = _prev2_handle_extra_command(user_text)

    if reply:
        _log_history(user_text, reply)
    return reply
