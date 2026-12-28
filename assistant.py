import arya_offline
import arya_coder
import time as _t
LAST_SPOKEN = ""
import arya_duck
import arya_log
import arya_hud
import arya_monitor
import arya_notify
import arya_vision
import arya_actions
import arya_music
import arya_voice
import arya_smart_pack as smart
import arya_ai
# --- ARYA ERROR LOGGER ---
import traceback as _tb, datetime as _dt
def log_error(context, err):
    try:
        with open("/data/data/com.termux/files/home/arya_error.log", "a", encoding="utf-8") as _ef:
            _ef.write(f"[{_dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}] {context}: {err}\n")
    except Exception:
        pass
# -------------------------

import arya_master_pack as master
import arya_mega_pack as mega
import arya_ultra_pack as ultra
import arya_pro_pack as app_pack
import arya_extras
USE_ELEVENLABS = False
import re
import arya_cloud
import sys
import asyncio
import datetime
import json
import os
import re
import subprocess
import threading
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import edge_tts
from google import genai

client = genai.Client()
VOICE = "hi-IN-SwaraNeural"
WAKE_WORDS = ["arya", "आर्या", "aarya", "आ रहा", "aria", "yaariyan", "यारियां", "ariyan"]
NOTES_FILE = os.path.expanduser("~/arya_notes.txt")
MEMORY_FILE = os.path.expanduser("~/arya_memory.json")
EXPENSE_FILE = os.path.expanduser("~/arya_expenses.txt")
BUDGET_FILE = os.path.expanduser("~/arya_budget.txt")
FACTS_FILE = os.path.expanduser("~/arya_facts.json")
DIARY_FILE = os.path.expanduser("~/arya_diary.txt")
TELEGRAM_BOT_TOKEN = os.environ.get("ARYA_TG_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("ARYA_TG_CHAT_ID", "")

music_process = None
current_mode = "normal"  # normal, funny, serious, gutter, girlfriend
low_battery_alerted = False
REMINDERS = []  # [(HH:MM, msg)]

def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_memory(history):
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history[-20:], f, ensure_ascii=False, indent=2)
    except Exception:
        pass

chat_history = load_memory()

APP_PACKAGES = {
    "instagram": "com.instagram.android",
    "insta": "com.instagram.android",
    "whatsapp": "com.whatsapp",
    "youtube": "com.google.android.youtube",
    "chrome": "com.android.chrome",
    "camera": "com.android.camera",
    "settings": "com.android.settings",
    "free fire": "com.dts.freefireth",
    "freefire": "com.dts.freefireth",
    "telegram": "org.telegram.messenger",
    "spotify": "com.spotify.music",
    "maps": "com.google.android.apps.maps",
    "gmail": "com.google.android.gm",
    "play store": "com.android.vending",
}

def open_app(app_name):
    name = app_name.lower().strip()
    pkg = None
    for k, v in APP_PACKAGES.items():
        if k in name:
            pkg = v
            break
    if not pkg:
        # Fallback: direct URL ya intent try karo
        subprocess.run(["termux-open-url", f"https://www.{name.replace(' ', '')}.com"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        speak(f"{app_name} kholne ki koshish kar rahi hoon.")
        arya_log.push("ARYA", f"{app_name} kholne ki koshish kar rahi hoon.")
        return
    try:
        r = subprocess.run(["monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1"], capture_output=True, text=True, timeout=15)
        if r.returncode != 0:
            subprocess.run(["am", "start", "--user", "0", "-a", "android.intent.action.MAIN", "-c", "android.intent.category.LAUNCHER", "-p", pkg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        speak(f"{app_name} khol rahi hoon.")
        arya_log.push("ARYA", f"{app_name} khol rahi hoon.")
    except Exception:
        speak(f"{app_name} open nahi ho paya, kripya manually check karein.")

def insta_smart_comment(topic="a great post"):
    try:
        res = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Write one short, natural, friendly Instagram comment (max 8 words, no emojis, Hinglish or English) for: {topic}"
        )
        comment = re.sub(r'[\U00010000-\U0010ffff\u2600-\u27bf\u2300-\u23ff\u2b50\ufe0f]', '', res.text).strip().strip('"')
        subprocess.run(["termux-clipboard-set", comment], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["am", "broadcast", "-a", "com.arya.INSTA_AUTO"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        speak(f"Comment copy kar diya hai: {comment}. Ab Instagram open kar rahi hoon.")
        arya_log.push("ARYA", f"Comment copy kar diya hai: {comment}. Ab Instagram open kar rahi hoon.")
    except Exception:
        speak("Comment banane mein dikkat aayi.")
        arya_log.push("ARYA", "Comment banane mein dikkat aayi.")

# --- ARYA UPGRADE: MEMORY + OFFLINE PHONE CONTROL ---
import json, datetime

MEMORY_FILE = os.path.expanduser("~/arya_memory.json")
MAX_HISTORY = 6

def load_memory():
    try:
        if os.path.exists(MEMORY_FILE):
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return []

def save_memory(history):
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history[-MAX_HISTORY:], f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def ask_gemini_with_memory(user_text):
    history = load_memory()
    context_lines = [f"{m['role']}: {m['text']}" for m in history[-MAX_HISTORY:]]
    user_text = (
        "You are Arya, a helpful, concise voice assistant speaking in natural Hinglish or Hindi. "
        "Keep answers short (1-2 sentences) and without emojis.\n\n"
        "Conversation history:\n" + "\n".join(context_lines) +
        f"\nUser: {user_text}\nArya:"
    )
    res = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=user_text
    )
    reply = (res.text or "").strip()
    history.append({"role": "User", "text": user_text})
    history.append({"role": "Arya", "text": reply})
    save_memory(history)
    return reply

def offline_phone_control(q):
    ql = q.lower()
    # Torch
    if any(w in ql for w in ["torch on", "flashlight on", "light on", "torch jalao", "flash jalao"]):
        subprocess.run(["termux-torch", "on"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        speak("Torch on kar di hai.")
        arya_log.push("ARYA", "Torch on kar di hai.")
        return True
    if any(w in ql for w in ["torch off", "flashlight off", "light off", "torch band", "flash band"]):
        subprocess.run(["termux-torch", "off"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        speak("Torch band kar di hai.")
        arya_log.push("ARYA", "Torch band kar di hai.")
        return True
    # Battery
    if any(w in ql for w in ["battery", "charge", "kitna percent"]):
        try:
            out = subprocess.check_output(["termux-battery-status"], text=True, timeout=15)
            data = json.loads(out)
            pct = data.get("percentage", "?")
            status = data.get("status", "")
            msg = f"Battery {pct} percent hai"
            if status == "CHARGING":
                msg += " aur phone charge ho raha hai."
            else:
                msg += "."
            speak(msg)
            arya_log.push("ARYA", msg)
        except Exception:
            speak("Battery status nahi mil paya.")
            arya_log.push("ARYA", "Battery status nahi mil paya.")
        return True
    # Time / Date
    if any(w in ql for w in ["time kya", "kitna baja", "samay", "what time"]):
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"Abhi {now} baje hain.")
        arya_log.push("ARYA", f"Abhi {now} baje hain.")
        return True
    if any(w in ql for w in ["date kya", "aaj kaun si tarikh", "today date", "aaj date"]):
        today = datetime.datetime.now().strftime("%d %B %Y")
        speak(f"Aaj {today} hai.")
        arya_log.push("ARYA", f"Aaj {today} hai.")
        return True
    # Volume
    if any(w in ql for w in ["volume full", "awaz full", "volume max"]):
        subprocess.run(["termux-volume", "music", "15"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        speak("Volume full kar diya hai.")
        arya_log.push("ARYA", "Volume full kar diya hai.")
        return True
    if any(w in ql for w in ["volume low", "awaz kam", "volume kam"]):
        subprocess.run(["termux-volume", "music", "4"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        speak("Volume kam kar diya hai.")
        arya_log.push("ARYA", "Volume kam kar diya hai.")
        return True
    # Memory Clear
    if any(w in ql for w in ["memory clear", "sab bhool jao", "reset chat"]):
        save_memory([])
        speak("Maine purani baatein bhool gayi hain, fresh start karte hain.")
        return True
    return False
# --- END ARYA UPGRADE ---

def speak(text):
    global LAST_SPOKEN
    LAST_SPOKEN = str(text).lower()
    try:
        print(f"ARYA: {text}")
        arya_voice.speak_natural(text)
        time.sleep(1.2)
        return
    except Exception:
        pass
    if USE_ELEVENLABS and 'elevenlabs_speak' in globals() and elevenlabs_speak(text):
        return
    print(f"\nArya ({current_mode}): {text}\n")
    clean_text = text.replace('"', '').replace('*', '').replace('`', '')

    rm={"girlfriend":"-5%","gutter":"+12%","funny":"+8%","serious":"+0%","normal":"+2%"}
    pm={"girlfriend":"+4Hz","gutter":"-3Hz","funny":"+5Hz","serious":"-2Hz","normal":"+0Hz"}
    async def _generate():
        communicate = edge_tts.Communicate(clean_text, VOICE, rate=rm.get(current_mode,"+0%"), pitch=pm.get(current_mode,"+0Hz"))
        await communicate.save("reply.mp3")

    try:
        asyncio.run(_generate())
        subprocess.run(["mpv", "--no-terminal", "reply.mp3"])
        if os.path.exists("reply.mp3"): os.remove("reply.mp3")
    except Exception as e:
        print(f"TTS error: {e}")
        subprocess.run(["termux-tts-speak", "-r", "1.05", "-p", "0.95", clean_text])

def listen(active=False):
    try:
        user_text = f"Sun rahi hoon [{current_mode}]... (Boliye)" if active else "Sleep mode... ('Arya' bolkar jagayein)"
        print(user_text)
        result = subprocess.run(
            ["termux-speech-to-text"],
            capture_output=True,
            text=True,
            timeout=15
        )
        _txt = (result.stdout or "").strip()
        if _txt: print(f"[DEBUG_MIC] {_txt}")
        return _txt
    except Exception as e:
        print(f"Mic error: {e}")
        try:
            _typed = input("Command likhein (ya Enter dabakar chhodein): ").strip()
            if _typed:
                return _typed
        except Exception:
            pass
        return ""

def battery_monitor():
    """Background mein low battery check karta hai"""
    global low_battery_alerted
    while True:
        try:
            res = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=15)
            info = json.loads(res.stdout)
            pct = int(info.get("percentage", 100))
            status = info.get("status", "")
            if pct <= 15 and status != "CHARGING" and not low_battery_alerted:
                low_battery_alerted = True
                speak(f"Rajababu, phone ki battery sirf {pct} percent bachi hai. Please charger laga lo.")
            elif pct > 20:
                low_battery_alerted = False
        except Exception:
            pass
        time.sleep(120)

def clean_query(query, extra_remove=None):
    clean_q = query.lower()
    remove_words = [
        "open youtube", "youtube par", "youtube mein", "youtube me", "youtube",
        "यूट्यूब", "u tube", "utube", "background mein", "background me", "background",
        "audio", "mpv", "play karo", "play", "kholo", "open", "karo", "chalao",
        "bajao", "lagao", "mein", "me", "par",
        "ka", "ki", "ke", "google", "search", "dhundho", "maps", "map", "rasta",
        "note", "likho", "save", "remember", "yaad rakhna", "call", "ko", "phone"
    ] + WAKE_WORDS + (extra_remove or [])
    for w in remove_words:
        clean_q = re.sub(r"\b" + re.escape(w) + r"\b", " ", clean_q)
    return " ".join(clean_q.split()).strip()

def stop_background_music(silent=False):
    global music_process
    if music_process and music_process.poll() is None:
        music_process.terminate()
        music_process = None
        speak("Background gaana rok diya, Rajababu.")
    else:
        subprocess.run(["pkill", "-f", "mpv --no-video"])
        if not silent: speak("Koi background gaana nahi chal raha tha.")

def play_background_music(query):
    global music_process
    stop_background_music()
    clean_q = clean_query(query)
    if not clean_q:
        speak("Kaun sa gaana background mein chalana hai, Rajababu?")
        return
    speak(f"{clean_q} background mein play kar rahi hoon. Rokne ke liye 'gaana roko' bolna.")
    arya_log.push("ARYA", f"{clean_q} background mein play kar rahi hoon. Rokne ke liye 'gaana roko' bolna.")
    try:
        res = subprocess.run(
            ["yt-dlp", f"ytsearch1:{clean_q}", "-f", "bestaudio", "-g", "--no-warnings"],
            capture_output=True, text=True, timeout=20
        )
        lines = [line.strip() for line in res.stdout.splitlines() if line.strip()]
        if not lines:
            raise ValueError("Audio stream URL nahi mila")
        music_process = subprocess.Popen(["mpv", "--no-video", "--no-terminal", lines[0]])
    except Exception as e:
        print(f"Background Music Error: {e}")
        speak("Background mein gaana chalane mein dikkat aayi.")
        arya_log.push("ARYA", "Background mein gaana chalane mein dikkat aayi.")

def open_youtube(query):
    clean_q = clean_query(query)
    if not clean_q:
        speak("YouTube khol rahi hoon.")
        arya_log.push("ARYA", "YouTube khol rahi hoon.")
        subprocess.run(["termux-open-url", "vnd.youtube://"])
        input("\n[YouTube khul gaya... Dobara sunne ke liye Enter dabayein] ")
        return
    speak(f"Main {clean_q} play kar raha hoon.")
    arya_log.push("ARYA", f"Main {clean_q} play kar raha hoon.")
    try:
        res = subprocess.run(
            ["yt-dlp", f"ytsearch1:{clean_q}", "--get-id", "--no-warnings"],
            capture_output=True, text=True, timeout=15
        )
        lines = [line.strip() for line in res.stdout.splitlines() if line.strip()]
        if not lines:
            raise ValueError("Video ID nahi mili")
        subprocess.run(["termux-open-url", f"vnd.youtube://{lines[0]}"])
        input("\n[Gaana chal raha hai... Dobara sunne ke liye Enter dabayein] ")
    except Exception as e:
        print(f"YouTube error: {e}")
        encoded = urllib.parse.quote(clean_q)
        subprocess.run(["termux-open-url", f"https://www.youtube.com/results?search_query={encoded}"])
        input("\n[App khul gaya... Dobara sunne ke liye Enter dabayein] ")

def handle_wifi_info():
    try:
        res = subprocess.run(["termux-wifi-connectioninfo"], capture_output=True, text=True, timeout=15)
        info = json.loads(res.stdout)
        ssid = info.get("ssid", "Unknown")
        ip = info.get("ip", "Unknown")
        speed = info.get("link_speed_mbps", "?")
        speak(f"Aap {ssid} Wi-Fi se jude hain. Aapka IP address {ip} hai aur link speed {speed} Mbps hai.")
        arya_log.push("ARYA", f"Aap {ssid} Wi-Fi se jude hain. Aapka IP address {ip} hai aur link speed {speed} Mbps hai.")
    except Exception as e:
        print(f"Wi-Fi error: {e}")
        speak("Wi-Fi info nahi mil payi. Check karein ki Wi-Fi ON hai aur Termux:API permission hai.")
        arya_log.push("ARYA", "Wi-Fi info nahi mil payi. Check karein ki Wi-Fi ON hai aur Termux:API permission hai.")

def handle_good_morning():
    now = datetime.datetime.now()
    date_str = now.strftime("%d %B %Y, %A")
    time_str = now.strftime("%I:%M %p")
    brief = f"Good morning Rajababu! Aaj {date_str} hai aur abhi {time_str} ho rahe hain. "

    try:
        res = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=15)
        pct = json.loads(res.stdout).get("percentage", "?")
        brief += f"Aapki battery {pct} percent hai. "
    except Exception:
        pass

    try:
        req = urllib.request.Request("https://wttr.in/?format=%C+%t", headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            brief += f"Bahar ka mausam hai {resp.read().decode('utf-8').strip()}. "
    except Exception:
        pass

    try:
        with urllib.request.urlopen("https://news.google.com/rss?hl=hi&gl=IN&ceid=IN:hi", timeout=8) as resp:
            root = ET.fromstring(resp.read())
        items = root.findall(".//item")[:3]
        headlines = [item.find("title").text.split(" - ")[0] for item in items if item.find("title") is not None]
        if headlines:
            brief += "Top 3 khabrein hain: " + ". ".join(headlines)
    except Exception:
        pass

    speak(brief)
    arya_log.push("ARYA", brief)

def handle_call(query):
    digits = "".join(re.findall(r"\d+", query))
    if len(digits) >= 10:
        speak(f"{digits} par call laga rahi hoon.")
        arya_log.push("ARYA", f"{digits} par call laga rahi hoon.")
        subprocess.run(["termux-telephony-call", digits])
        return
    name = clean_query(query, ["lagao", "laga", "dial", "कॉल", "फोन"])
    if not name:
        speak("Kisko call lagana hai, Rajababu?")
        return
    try:
        res = subprocess.run(["termux-contact-list"], capture_output=True, text=True, timeout=10)
        contacts = json.loads(res.stdout)
        for c in contacts:
            if name in c.get("name", "").lower():
                number = c.get("number", "").replace(" ", "")
                speak(f"{c.get('name')} ko call laga rahi hoon.")
                arya_log.push("ARYA", f"{c.get('name')} ko call laga rahi hoon.")
                subprocess.run(["termux-telephony-call", number])
                return
        speak(f"Contacts mein {name} naam nahi mila.")
        arya_log.push("ARYA", f"Contacts mein {name} naam nahi mila.")
    except Exception as e:
        print(f"Call error: {e}")
        speak("Contacts access karne mein dikkat aayi.")
        arya_log.push("ARYA", "Contacts access karne mein dikkat aayi.")


def handle_send_sms(query):
    # Example: "9876543210 ko sms bhejo main aa raha hoon"
    digits = "".join(re.findall(r"\d+", query))
    if len(digits) >= 10:
        num = digits[:10]
        msg = re.sub(r".*(bhejo|send|likho|बोलो|भेजो)", "", query, flags=re.IGNORECASE).strip()
        if not msg:
            speak("Message mein kya likhna hai, Rajababu?")
            return
        try:
            subprocess.run(["termux-sms-send", "-n", num, msg], timeout=10)
            speak(f"{num} par SMS bhej diya: {msg}")
            arya_log.push("ARYA", f"{num} par SMS bhej diya: {msg}")
        except Exception as e:
            print(f"SMS send error: {e}")
            speak("SMS bhejne mein dikkat aayi. Termux:API SMS permission check karein.")
            arya_log.push("ARYA", "SMS bhejne mein dikkat aayi. Termux:API SMS permission check karein.")
    else:
        speak("SMS bhejne ke liye 10 digit ka number bhi boliye.")
        arya_log.push("ARYA", "SMS bhejne ke liye 10 digit ka number bhi boliye.")

def handle_sms():
    try:
        res = subprocess.run(["termux-sms-list", "-l", "3"], capture_output=True, text=True, timeout=10)
        msgs = json.loads(res.stdout)
        if not msgs:
            speak("Koi naya message nahi mila.")
            arya_log.push("ARYA", "Koi naya message nahi mila.")
            return
        latest = msgs[0]
        speak(f"Aakhiri message {latest.get('number', 'Unknown')} se aaya hai: {latest.get('body', '')[:150]}")
    except Exception as e:
        print(f"SMS error: {e}")
        speak("SMS padhne mein dikkat aayi.")
        arya_log.push("ARYA", "SMS padhne mein dikkat aayi.")

def handle_location():
    try:
        speak("Location check kar rahi hoon.")
        arya_log.push("ARYA", "Location check kar rahi hoon.")
        res = subprocess.run(["termux-location"], capture_output=True, text=True, timeout=15)
        loc = json.loads(res.stdout)
        lat, lon = loc.get("latitude"), loc.get("longitude")
        if lat and lon:
            speak(f"Aapki location hai latitude {lat:.3f}, longitude {lon:.3f}.")
            subprocess.run(["termux-open-url", f"https://www.google.com/maps?q={lat},{lon}"])
            input("\n[Maps khul gaya... Dobara sunne ke liye Enter dabayein] ")
        else:
            speak("Location nahi mil payi.")
            arya_log.push("ARYA", "Location nahi mil payi.")
    except Exception as e:
        print(f"Location error: {e}")
        speak("Location access karne mein error aaya.")
        arya_log.push("ARYA", "Location access karne mein error aaya.")

def handle_camera(low):
    cam_id = "1" if any(w in low for w in ["selfie", "front", "aage"]) else "0"
    filename = os.path.expanduser(f"~/arya_photo_{int(time.time())}.jpg")
    speak("Photo khinch rahi hoon, smile!")
    try:
        subprocess.run(["termux-camera-photo", "-c", cam_id, filename], timeout=10)
        speak("Photo save ho gayi.")
        arya_log.push("ARYA", "Photo save ho gayi.")
        print(f"Saved: {filename}")
    except Exception as e:
        print(f"Camera error: {e}")
        speak("Photo lene mein dikkat aayi.")
        arya_log.push("ARYA", "Photo lene mein dikkat aayi.")

def handle_timer(query):
    nums = re.findall(r"\d+", query)
    if not nums:
        speak("Kitne minute ya second ka timer lagana hai?")
        arya_log.push("ARYA", "Kitne minute ya second ka timer lagana hai?")
        return
    val = int(nums[0])
    is_sec = any(w in query.lower() for w in ["sec", "second", "सेकंड"])
    seconds = val if is_sec else val * 60
    unit = "second" if is_sec else "minute"
    speak(f"{val} {unit} ka timer laga diya, Rajababu.")

    def _alert():
        time.sleep(seconds)
        speak(f"Rajababu! Aapka {val} {unit} ka timer poora ho gaya hai.")
        arya_log.push("ARYA", f"Rajababu! Aapka {val} {unit} ka timer poora ho gaya hai.")

    threading.Thread(target=_alert, daemon=True).start()

def tell_time_date(low):
    now = datetime.datetime.now()
    if any(w in low for w in ["date", "tarikh", "tarkih", "din", "today", "aaj kya"]):
        speak(f"Aaj {now.strftime('%d %B %Y, %A')} hai, Rajababu.")
    else:
        speak(f"Abhi {now.strftime('%I:%M %p')} ho rahe hain, Rajababu.")

def get_weather():
    speak("Mausam check kar rahi hoon.")
    arya_log.push("ARYA", "Mausam check kar rahi hoon.")
    try:
        req = urllib.request.Request("https://wttr.in/?format=%C+%t", headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            speak(f"Abhi bahar ka mausam hai: {resp.read().decode('utf-8').strip()}")
            arya_log.push("ARYA", f"Abhi bahar ka mausam hai: {resp.read().decode('utf-8').strip()}")
    except Exception as e:
        print(f"Weather error: {e}")
        speak("Abhi mausam ki jankari nahi mil pa rahi hai.")
        arya_log.push("ARYA", "Abhi mausam ki jankari nahi mil pa rahi hai.")

_CACHED_NEWS = []
_NEWS_TIME = 0

def _refresh_news_bg():
    global _CACHED_NEWS, _NEWS_TIME
    while True:
        try:
            url = "https://news.google.com/rss?hl=hi&gl=IN&ceid=IN:hi"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            xml_data = urllib.request.urlopen(req, timeout=8).read()
            root = ET.fromstring(xml_data)
            items = root.findall(".//item")[:3]
            _CACHED_NEWS = [i.find("title").text.split(" - ")[0].strip() for i in items if i.find("title") is not None]
            _NEWS_TIME = time.time()
        except Exception:
            pass
        time.sleep(600)  # Har 10 minute mein background mein update

def get_news():
    if _CACHED_NEWS:
        speak("Aaj ki top 3 khabrein hain: " + ". ".join(_CACHED_NEWS))
        arya_log.push("ARYA", "Aaj ki top 3 khabrein hain: " + ". ".join(_CACHED_NEWS))
        return
    speak("Aaj ki taaza khabrein bata rahi hoon.")
    arya_log.push("ARYA", "Aaj ki taaza khabrein bata rahi hoon.")
    try:
        with urllib.request.urlopen("https://news.google.com/rss?hl=hi&gl=IN&ceid=IN:hi", timeout=6) as resp:
            root = ET.fromstring(resp.read())
        items = root.findall(".//item")[:3]
        headlines = [item.find("title").text.split(" - ")[0].strip() for item in items if item.find("title") is not None]
        if headlines:
            speak("Top 3 khabrein hain: " + ". ".join(headlines))
            arya_log.push("ARYA", "Top 3 khabrein hain: " + ". ".join(headlines))
        else:
            speak("Abhi koi khabar nahi mili.")
            arya_log.push("ARYA", "Abhi koi khabar nahi mili.")
    except Exception:
        speak("News laane mein thodi dikkat aayi.")
        arya_log.push("ARYA", "News laane mein thodi dikkat aayi.")

def handle_battery():
    try:
        res = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=15)
        info = json.loads(res.stdout)
        pct = info.get("percentage", "?")
        status = info.get("status", "")
        msg = f"Aapke phone ki battery {pct} percent hai"
        msg += " aur charging par hai." if status == "CHARGING" else "."
        speak(msg)
        arya_log.push("ARYA", msg)
    except Exception as e:
        print(f"Battery error: {e}")
        speak("Battery status nahi padh pa rahi.")
        arya_log.push("ARYA", "Battery status nahi padh pa rahi.")

def handle_torch(low):
    if any(w in low for w in ["off", "band", "bujha"]):
        subprocess.run(["termux-torch", "off"])
        speak("Torch band kar di.")
        arya_log.push("ARYA", "Torch band kar di.")
    else:
        subprocess.run(["termux-torch", "on"])
        speak("Torch chalu kar di.")
        arya_log.push("ARYA", "Torch chalu kar di.")

def handle_volume(low):
    try:
        if any(w in low for w in ["full", "zyada", "badha", "100", "max"]):
            subprocess.run(["termux-volume", "music", "15"])
            speak("Volume full kar diya.")
            arya_log.push("ARYA", "Volume full kar diya.")
        elif any(w in low for w in ["kam", "low", "mute", "zero"]):
            subprocess.run(["termux-volume", "music", "3"])
            speak("Volume kam kar diya.")
            arya_log.push("ARYA", "Volume kam kar diya.")
        else:
            subprocess.run(["termux-volume", "music", "8"])
            speak("Volume medium par set kar diya.")
            arya_log.push("ARYA", "Volume medium par set kar diya.")
    except Exception as e:
        print(f"Volume error: {e}")
        speak("Volume change karne mein error aaya.")
        arya_log.push("ARYA", "Volume change karne mein error aaya.")

def handle_brightness(low):
    try:
        if any(w in low for w in ["full", "zyada", "badha", "max"]):
            subprocess.run(["termux-brightness", "255"])
            speak("Brightness full kar di.")
            arya_log.push("ARYA", "Brightness full kar di.")
        elif any(w in low for w in ["kam", "low", "dim"]):
            subprocess.run(["termux-brightness", "50"])
            speak("Brightness kam kar di.")
            arya_log.push("ARYA", "Brightness kam kar di.")
        else:
            subprocess.run(["termux-brightness", "140"])
            speak("Brightness normal kar di.")
            arya_log.push("ARYA", "Brightness normal kar di.")
    except Exception as e:
        print(f"Brightness error: {e}")
        speak("Brightness change karne mein error aaya.")
        arya_log.push("ARYA", "Brightness change karne mein error aaya.")

def handle_expense(query, low):
    if any(w in low for w in ["total","kitna hua","hisab batao","kharcha batao","summary","dikhao"]):
        if not os.path.exists(EXPENSE_FILE):
            speak("Abhi koi kharcha save nahi hai, Rajababu."); return
        t,ls=0,[]
        for l in open(EXPENSE_FILE,encoding="utf-8"):
            l=l.strip()
            if l:
                ls.append(l); m=re.search(r"(\d+)",l.split("|")[-1])
                if m: t+=int(m.group(1))
        speak(f"Total kharcha {t} rupaye hai. Aakhiri entry: {ls[-1] if ls else None}.")
        arya_log.push("ARYA", f"Total kharcha {t} rupaye hai. Aakhiri entry: {ls[-1] if ls else None}.")
    else:
        ns=re.findall(r"\d+",query)
        if not ns: speak("Kitne rupaye ka kharcha likhna hai?"); return
        amt=int(ns[0])
        it=re.sub(r"\d+","",clean_query(query,["rupaye","rupees","rs","kharcha","hisab","likho","add","jodo","ke","ka","रुपये","खर्चा","हिसाब"])).strip() or "Other"
        open(EXPENSE_FILE,"a",encoding="utf-8").write(f"[{datetime.datetime.now().strftime("%d-%m %I:%M %p")}] {it} | {amt}\n")
        speak(f"Hisab mein {amt} rupaye ({it}) likh liya, Rajababu.")


def get_budget():
    if os.path.exists(BUDGET_FILE):
        try:
            return int(open(BUDGET_FILE,encoding="utf-8").read().strip())
        except Exception:
            pass
    return 0

def handle_budget(query):
    ns=re.findall(r"\d+",query)
    if not ns:
        b=get_budget()
        speak(f"Abhi aapka budget {b} rupaye set hai, Rajababu." if b else "Abhi koi budget set nahi hai.")
        return
    amt=int(ns[0])
    open(BUDGET_FILE,"w",encoding="utf-8").write(str(amt))
    speak(f"Monthly budget {amt} rupaye set kar diya, Rajababu.")

def get_total_expense():
    if not os.path.exists(EXPENSE_FILE):
        return 0
    t=0
    for l in open(EXPENSE_FILE,encoding="utf-8"):
        l=l.strip()
        if l:
            m=re.search(r"(\d+)",l.split("|")[-1])
            if m: t+=int(m.group(1))
    return t

def launch_app(low):
    apps={
        "camera":"com.android.camera",
        "कैमरा":"com.android.camera",
        "settings":"com.android.settings",
        "सेटिंग":"com.android.settings",
        "calculator":"com.google.android.calculator",
        "कैलकुलेटर":"com.google.android.calculator",
        "gallery":"com.google.android.apps.photos",
        "गैलरी":"com.google.android.apps.photos",
        "free fire":"com.dts.freefireth",
        "freefire":"com.dts.freefireth",
        "फ्री फायर":"com.dts.freefireth"
    }
    for k,pkg in apps.items():
        if k in low:
            speak(f"{k} khol rahi hoon.")
            arya_log.push("ARYA", f"{k} khol rahi hoon.")
            subprocess.run(["monkey","-p",pkg,"-c","android.intent.category.LAUNCHER","1"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            return True
    return False

def handle_volume_step(low):
    try:
        res=subprocess.run(["termux-volume"],capture_output=True,text=True,timeout=15)
        data=json.loads(res.stdout)
        cur=next((x["volume"] for x in data if x.get("stream")=="music"),8)
        if any(w in low for w in ["badha","zyada","up","tez","ऊपर","बढ़ा"]):
            nv=min(15,cur+2)
            subprocess.run(["termux-volume","music",str(nv)])
            speak(f"Volume badha kar {nv} kar diya.")
            arya_log.push("ARYA", f"Volume badha kar {nv} kar diya.")
        elif any(w in low for w in ["kam","down","dheere","कम","नीचे"]):
            nv=max(0,cur-2)
            subprocess.run(["termux-volume","music",str(nv)])
            speak(f"Volume kam kar ke {nv} kar diya.")
            arya_log.push("ARYA", f"Volume kam kar ke {nv} kar diya.")
        else:
            return False
        return True
    except Exception:
        return False

def telegram_loop():
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    offset=0
    while True:
        try:
            url=f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates?offset={offset}&timeout=10"
            data=json.loads(urllib.request.urlopen(url,timeout=15).read().decode())
            for u in data.get("result",[]):
                offset=u["update_id"]+1
                msg=u.get("message",{})
                if str(msg.get("chat",{}).get("id"))!=str(TELEGRAM_CHAT_ID):
                    continue
                _t_low = msg.get("text", "").lower().strip()
                if _t_low in ["notif", "notification", "notifications"]:
                    try:
                        import arya_features as af
                        _nr = af.read_notifications()
                        urllib.request.urlopen(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote(_nr[:3500])}", timeout=10)
                    except Exception as _e:
                        pass
                    continue
                elif _t_low == "battery":
                    try:
                        _bo = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=8).stdout
                        _bd = json.loads(_bo) if _bo.strip() else {}
                        _bm = f"Battery: {_bd.get('percentage', '?')}% ({_bd.get('status', '')})"
                        urllib.request.urlopen(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote(_bm)}", timeout=10)
                    except Exception:
                        pass
                    continue
                elif _t_low in ["notes", "note"]:
                    try:
                        import arya_mega_pack as _mp
                        _nm = _mp.read_notes_summary()
                        urllib.request.urlopen(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote(_nm[:3500])}", timeout=10)
                    except Exception:
                        pass
                    continue
                elif _t_low == "photo":
                    try:
                        _pp = "/data/data/com.termux/files/home/tg_cam.jpg"
                        subprocess.run(["termux-camera-photo", "-c", "0", _pp], timeout=15)
                        subprocess.run(["curl", "-s", "-X", "POST", f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto", "-F", f"chat_id={TELEGRAM_CHAT_ID}", "-F", f"photo=@{_pp}"], timeout=25)
                    except Exception:
                        pass
                    continue
                elif _t_low == "location":
                    try:
                        _lo = subprocess.run(["termux-location", "-p", "gps", "-r", "once"], capture_output=True, text=True, timeout=20).stdout
                        urllib.request.urlopen(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote(_lo[:3500] or 'Location unavailable')}", timeout=10)
                    except Exception:
                        pass
                    continue
                elif _t_low in ["backup", "zip backup"]:
                    try:
                        import arya_master_pack as _msp
                        _zr = _msp.create_and_send_zip_backup()
                        urllib.request.urlopen(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote(str(_zr))}", timeout=10)
                    except Exception:
                        pass
                    continue
                elif _t_low in ["git backup", "github backup"]:
                    try:
                        _go = subprocess.run(["bash", "/data/data/com.termux/files/home/git_sync.sh"], capture_output=True, text=True, timeout=30)
                        _gm = (_go.stdout + _go.stderr).strip() or "Git sync done."
                        urllib.request.urlopen(f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote(_gm[:3500])}", timeout=10)
                    except Exception as _ge:
                        try:
                            import arya_config as _cfg
                            _cfg.log_error("telegram.git_sync", _ge)
                        except Exception:
                            pass
                    continue
                txt=msg.get("text","").strip()
                def send_tg(reply):
                    ru=f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote(reply)}"
                    urllib.request.urlopen(ru,timeout=10)
                if txt=="/battery":
                    r=json.loads(subprocess.run(["termux-battery-status"],capture_output=True,text=True).stdout)
                    send_tg(f"Battery: {r.get("percentage")}% ({r.get("status")})")
                elif txt=="/location":
                    r=json.loads(subprocess.run(["termux-location"],capture_output=True,text=True,timeout=15).stdout)
                    send_tg(f"https://www.google.com/maps?q={r.get("latitude")},{r.get("longitude")}")
                elif txt.startswith("/say "):
                    speak(txt[5:])
                    arya_log.push("ARYA", txt[5:])
                    send_tg("Bol diya!")
                elif txt=="/photo":
                    fn=os.path.expanduser(f"~/arya_tg_{int(time.time())}.jpg")
                    subprocess.run(["termux-camera-photo","-c","0",fn],timeout=10)
                    if os.path.exists(fn):
                        subprocess.run(["curl","-s","-X","POST",f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto","-F",f"chat_id={TELEGRAM_CHAT_ID}","-F",f"photo=@{fn}"],stdout=subprocess.DEVNULL)
                        os.remove(fn)
                    else:
                        send_tg("Photo lene mein dikkat aayi.")
                elif txt=="/backup":
                    send_telegram_backup()
                    send_tg("Backup files bhej di gayi!")
                elif txt=="/alarm":
                    subprocess.run(["termux-volume","music","15"])
                    fn=os.path.expanduser(f"~/arya_intruder_{int(time.time())}.jpg")
                    subprocess.run(["termux-camera-photo","-c","1",fn],timeout=10)
                    speak("Alert! Security alarm baj raha hai!")
                    arya_log.push("ARYA", "Alert! Security alarm baj raha hai!")
                    if os.path.exists(fn):
                        subprocess.run(["curl","-s","-X","POST",f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendPhoto","-F",f"chat_id={TELEGRAM_CHAT_ID}","-F",f"photo=@{fn}"],stdout=subprocess.DEVNULL)
                        os.remove(fn)
                    send_tg("Alarm trigger hua aur front photo bhej di gayi!")
        except Exception:
            time.sleep(5)



def load_facts():
    if os.path.exists(FACTS_FILE):
        try:
            with open(FACTS_FILE, encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return []

def save_fact(fact_text):
    facts = load_facts()
    facts.append(fact_text.strip())
    with open(FACTS_FILE, "w", encoding="utf-8") as f:
        json.dump(facts, f, ensure_ascii=False, indent=2)

def handle_facts(query, low):
    if any(w in low for w in ["yaad rakhna", "remember", "save fact", "याद रखना"]):
        fact = re.sub(r".*(yaad rakhna|remember|save fact|याद रखना)", "", query, flags=re.IGNORECASE).strip(" ,.:-")
        if fact:
            save_fact(fact)
            speak(f"Hamesha ke liye yaad rakh liya: {fact}")
            arya_log.push("ARYA", f"Hamesha ke liye yaad rakh liya: {fact}")
        else:
            speak("Kya yaad rakhna hai, Rajababu?")
        return True
    elif any(w in low for w in ["kya yaad hai", "meri facts", "saved facts", "क्या याद है"]):
        facts = load_facts()
        if facts:
            speak("Mujhe ye baatein yaad hain: " + ". ".join(facts[-5:]))
            arya_log.push("ARYA", "Mujhe ye baatein yaad hain: " + ". ".join(facts[-5:]))
        else:
            speak("Abhi koi permanent fact save nahi hai.")
            arya_log.push("ARYA", "Abhi koi permanent fact save nahi hai.")
        return True
    return False

def send_telegram_backup():
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        speak("Telegram set nahi hai, backup nahi bhej sakti.")
        return
    files = [EXPENSE_FILE, BUDGET_FILE, FACTS_FILE, os.path.expanduser("~/arya_notes.txt")]
    sent = 0
    for fp in files:
        if os.path.exists(fp):
            subprocess.run([
                "curl", "-s", "-X", "POST",
                f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendDocument",
                "-F", f"chat_id={TELEGRAM_CHAT_ID}",
                "-F", f"document=@{fp}"
            ], stdout=subprocess.DEVNULL)
            sent += 1
    speak(f"Telegram par {sent} backup files bhej di hain, Rajababu.")

def handle_whatsapp(query):
    digits = "".join(re.findall(r"\d+", query))
    if len(digits) < 10:
        speak("WhatsApp bhejne ke liye 10 digit ka number bhi boliye.")
        arya_log.push("ARYA", "WhatsApp bhejne ke liye 10 digit ka number bhi boliye.")
        return
    num = "91" + digits[-10:]
    msg = re.sub(r".*(whatsapp|मैसेज|message|bhejo|karo)", "", query, flags=re.IGNORECASE).strip(" ,.:-")
    url = f"https://wa.me/{num}?text={urllib.parse.quote(msg)}"
    speak(f"WhatsApp chat khol rahi hoon.")
    arya_log.push("ARYA", f"WhatsApp chat khol rahi hoon.")
    subprocess.run(["termux-open-url", url])

def check_internet():
    try:
        t0 = time.time()
        urllib.request.urlopen("https://www.google.com", timeout=15)
        ms = int((time.time() - t0) * 1000)
        speak(f"Internet sahi chal raha hai, ping lagbhag {ms} milliseconds hai.")
    except Exception:
        speak("Internet connect nahi ho pa raha hai, Rajababu.")


def handle_morning_briefing():
    now = datetime.datetime.now()
    date_str = now.strftime("%d %B %Y")
    time_str = now.strftime("%I:%M %p")
    try:
        b = json.loads(subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=3).stdout).get("percentage", "?")
    except Exception:
        b = "?"
    total = get_total_expense()
    rem_count = len(REMINDERS) if "REMINDERS" in globals() else 0
    speak(f"Good morning Rajababu! Aaj {date_str} hai aur abhi {time_str} baje hain. Battery {b} percent hai. Aapka total kharcha {total} rupaye hai aur {rem_count} reminders set hain.")
    arya_log.push("ARYA", f"Good morning Rajababu! Aaj {date_str} hai aur abhi {time_str} baje hain. Battery {b} percent hai. Aapka total kharcha {total} rupaye hai aur {rem_count} reminders set hain.")

def handle_gaming_mode():
    speak("Gaming mode on kar rahi hoon! Volume badha kar Free Fire khol rahi hoon.")
    arya_log.push("ARYA", "Gaming mode on kar rahi hoon! Volume badha kar Free Fire khol rahi hoon.")
    subprocess.run(["termux-volume", "music", "13"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["monkey", "-p", "com.dts.freefireth", "-c", "android.intent.category.LAUNCHER", "1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["monkey", "-p", "com.dts.freefiremax", "-c", "android.intent.category.LAUNCHER", "1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def handle_diary(query, low):
    if any(w in low for w in ["diary mein likho", "diary likho", "डायरी में लिखो", "डायरी लिखो"]):
        entry = re.sub(r".*(diary mein likho|diary likho|डायरी में लिखो|डायरी लिखो)", "", query, flags=re.IGNORECASE).strip(" ,.:-")
        if not entry:
            speak("Diary mein kya likhna hai, Rajababu?")
            return True
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(DIARY_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {entry}\n")
        speak("Diary mein save kar diya, Rajababu.")
        return True
    elif any(w in low for w in ["purani diary", "diary padho", "डायरी पढ़ो", "पुरानी डायरी"]):
        if os.path.exists(DIARY_FILE):
            with open(DIARY_FILE, encoding="utf-8") as f:
                lines = [ln.strip() for ln in f if ln.strip()]
            if lines:
                speak("Aakhiri diary entry hai: " + lines[-1])
                arya_log.push("ARYA", "Aakhiri diary entry hai: " + lines[-1])
            else:
                speak("Diary abhi khali hai.")
                arya_log.push("ARYA", "Diary abhi khali hai.")
        else:
            speak("Abhi koi diary entry save nahi hai.")
            arya_log.push("ARYA", "Abhi koi diary entry save nahi hai.")
        return True
    return False

def handle_quick_math(query):
    # Basic voice math like "1500 ka 18 percent" or "25 + 40"
    m_pct = re.search(r"(\d+(?:\.\d+)?)\s*(?:ka|of)\s*(\d+(?:\.\d+)?)\s*(?:percent|%)", query, flags=re.IGNORECASE)
    if m_pct:
        base, pct = float(m_pct.group(1)), float(m_pct.group(2))
        ans = (base * pct) / 100
        speak(f"{base} ka {pct} percent {ans:g} hota hai.")
        arya_log.push("ARYA", f"{base} ka {pct} percent {ans:g} hota hai.")
        return True
    m_expr = re.search(r"(\d+(?:\.\d+)?)\s*([+\-*/x×])\s*(\d+(?:\.\d+)?)", query)
    if m_expr:
        a, op, b = float(m_expr.group(1)), m_expr.group(2), float(m_expr.group(3))
        if op in ("x", "×", "*"): ans = a * b
        elif op == "+": ans = a + b
        elif op == "-": ans = a - b
        elif op == "/": ans = a / b if b != 0 else 0
        else: return False
        speak(f"Iska jawab {ans:g} hai.")
        arya_log.push("ARYA", f"Iska jawab {ans:g} hai.")
        return True
    return False

def send_arya_notification():
    subprocess.run([
        "termux-notification",
        "--id", "arya_pro",
        "--title", "Arya PRO Active",
        "--content", "Background mein ready hoon, Rajababu!"
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def handle_phone_health():
    try:
        df_out = subprocess.run(["df", "-h", "/data"], capture_output=True, text=True, timeout=3).stdout.strip().splitlines()
        free_str = "pata nahi chala"
        if len(df_out) >= 2:
            parts = df_out[1].split()
            if len(parts) >= 4:
                free_str = f"{parts[3]} khali hai"
        mem_out = subprocess.run(["free", "-m"], capture_output=True, text=True, timeout=3).stdout.strip().splitlines()
        ram_str = "pata nahi chala"
        if len(mem_out) >= 2:
            mparts = mem_out[1].split()
            if len(mparts) >= 7:
                ram_str = f"{mparts[6]} MB available hai"
            elif len(mparts) >= 4:
                ram_str = f"{mparts[3]} MB free hai"
        speak(f"Phone health report: Storage {free_str}, aur RAM mein {ram_str}.")
    except Exception as e:
        print(f"Health error: {e}")
        speak("Phone status check karne mein dikkat aayi.")
        arya_log.push("ARYA", "Phone status check karne mein dikkat aayi.")

def handle_image_user_text(query):
    topic = re.sub(r".*(user_text likho|wallpaper idea|image user_text|प्रॉम्प्ट लिखो)", "", query, flags=re.IGNORECASE).strip(" ,.:-")
    if not topic:
        speak("Kis topic par AI image user_text banana hai, Rajababu?")
        return
    speak("Cinematic AI user_text bana rahi hoon.")
    arya_log.push("ARYA", "Cinematic AI user_text bana rahi hoon.")
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Write one detailed, cinematic English AI image generation user_text for: {topic}. Include lighting, camera angle, and style. Output only the user_text."
        )
        user_text_text = response.text.strip()
        subprocess.run(["termux-clipboard-set", user_text_text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
            ru = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote('AI Image Prompt:\n' + user_text_text)}"
            urllib.request.urlopen(ru, timeout=8)
        speak("Prompt clipboard aur Telegram par bhej diya hai!")
        arya_log.push("ARYA", "Prompt clipboard aur Telegram par bhej diya hai!")
    except Exception as e:
        print(f"Prompt error: {e}")
        speak("Prompt banane mein thodi dikkat aayi.")
        arya_log.push("ARYA", "Prompt banane mein thodi dikkat aayi.")

def handle_focus_timer(query):
    m = re.search(r"(\d+)", query)
    mins = int(m.group(1)) if m else 25
    speak(f"{mins} minute ka focus mode shuru kar diya. Kaam par dhyan dein, Rajababu!")
    def _timer():
        time.sleep(mins * 60)
        speak(f"Rajababu, {mins} minute ho gaye! Ab thoda break le lo.")
    threading.Thread(target=_timer, daemon=True).start()

def charging_monitor():
    last_status = None
    full_alerted = False
    while True:
        try:
            out = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=15).stdout
            data = json.loads(out)
            pct = data.get("percentage", 50)
            status = data.get("status", "UNKNOWN")
            if last_status is not None and status != last_status:
                if status == "CHARGING":
                    speak(f"Phone charge ho raha hai, battery {pct} percent hai.")
                    full_alerted = False
                elif status == "DISCHARGING":
                    speak(f"Charger hata diya gaya hai, battery {pct} percent hai.")
                    full_alerted = False
            if pct >= 100 and status in ("CHARGING", "FULL") and not full_alerted:
                speak("Rajababu, battery full ho gayi hai, charger nikaal lo!")
                full_alerted = True
            last_status = status
        except Exception:
            pass
        time.sleep(45)


LOGS_DIR = os.path.expanduser("~/arya_logs")
os.makedirs(LOGS_DIR, exist_ok=True)

def log_chat(role, text):
    try:
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        with open(os.path.join(LOGS_DIR, f"{today}.txt"), "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {role}: {text}\n")
    except Exception:
        pass

def handle_voice_call(query):
    name = re.sub(r".*(call lagao|call karo|call|कॉल लगाओ|कॉल करो)", "", query, flags=re.IGNORECASE).strip(" ,.:-")
    name = re.sub(r"\b(ko|to|को)\b", "", name, flags=re.IGNORECASE).strip()
    if not name:
        speak("Kisko call lagana hai, Rajababu?")
        return
    digits = "".join(re.findall(r"\d+", name))
    if len(digits) >= 10:
        speak(f"{digits[:10]} par call laga rahi hoon.")
        arya_log.push("ARYA", f"{digits[:10]} par call laga rahi hoon.")
        subprocess.run(["termux-telephony-call", digits[:10]])
        return
    try:
        out = subprocess.run(["termux-contact-list"], capture_output=True, text=True, timeout=6).stdout
        contacts = json.loads(out)
        for ct in contacts:
            cname = ct.get("name", "")
            num = ct.get("number", "")
            if name.lower() in cname.lower() and num:
                speak(f"{cname} ko call laga rahi hoon.")
                arya_log.push("ARYA", f"{cname} ko call laga rahi hoon.")
                subprocess.run(["termux-telephony-call", num])
                return
        speak(f"Contacts mein {name} nahi mila.")
        arya_log.push("ARYA", f"Contacts mein {name} nahi mila.")
    except Exception as e:
        print(f"Call error: {e}")
        speak("Contact read karne mein dikkat aayi. Termux:API permission check karein.")
        arya_log.push("ARYA", "Contact read karne mein dikkat aayi. Termux:API permission check karein.")

def handle_live_translate(query):
    target = "English"
    for lang in ["english", "hindi", "bhojpuri", "spanish", "french", "japanese"]:
        if lang in query.lower():
            target = lang.capitalize()
            break
    text = re.sub(r".*(translate karo|mein bolo|translate|अनुवाद करो|में बोलो)", "", query, flags=re.IGNORECASE).strip(" ,.:-")
    if not text:
        speak(f"{target} mein kya translate karna hai?")
        arya_log.push("ARYA", f"{target} mein kya translate karna hai?")
        return
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"Translate the following into {target}. Output only the translation: {text}"
        )
        ans = response.text.strip()
        subprocess.run(["termux-clipboard-set", ans], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        speak(ans)
        arya_log.push("ARYA", ans)
    except Exception as e:
        print(f"Translate error: {e}")
        speak("Translate karne mein dikkat aayi.")
        arya_log.push("ARYA", "Translate karne mein dikkat aayi.")

def handle_offline_fallback(low):
    if "time" in low or "samay" in low or "baje" in low:
        speak(f"Abhi {datetime.datetime.now().strftime('%I:%M %p')} baje hain.")
        arya_log.push("ARYA", f"Abhi {datetime.datetime.now().strftime('%I:%M %p')} baje hain.")
        return True
    elif "battery" in low:
        try:
            b = json.loads(subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=3).stdout).get("percentage", "?")
            speak(f"Battery {b} percent hai.")
            arya_log.push("ARYA", f"Battery {b} percent hai.")
        except Exception:
            speak("Battery status nahi mil paya.")
            arya_log.push("ARYA", "Battery status nahi mil paya.")
        return True
    elif "joke" in low or "chutkula" in low:
        speak("Offline joke: Programmer ko neend nahi aati, kyunki uske dimag mein infinite loop chalta rehta hai!")
        return True
    return False


def handle_weather():
    speak("Mausam check kar rahi hoon.")
    arya_log.push("ARYA", "Mausam check kar rahi hoon.")
    try:
        loc_out = subprocess.run(["termux-location", "-p", "network", "-r", "last"], capture_output=True, text=True, timeout=6).stdout
        loc = json.loads(loc_out) if loc_out.strip() else {}
        lat, lon = loc.get("latitude"), loc.get("longitude")
        if lat and lon:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current=temperature_2m,wind_speed_10m,precipitation&timezone=auto"
            data = json.loads(urllib.request.urlopen(url, timeout=8).read().decode("utf-8"))
            cur = data.get("current", {})
            temp = cur.get("temperature_2m", "?")
            wind = cur.get("wind_speed_10m", "?")
            rain = cur.get("precipitation", 0)
            rain_msg = "Halki baarish ho rahi hai." if rain and rain > 0 else "Baarish nahi hai."
            speak(f"Abhi temperature {temp} degree Celsius hai, hawa ki speed {wind} kilometer per hour hai. {rain_msg}")
        else:
            speak("Location nahi mil payi. Termux:API location permission on karein.")
            arya_log.push("ARYA", "Location nahi mil payi. Termux:API location permission on karein.")
    except Exception as e:
        print(f"Weather error: {e}")
        speak("Mausam check karne mein thodi dikkat aayi.")
        arya_log.push("ARYA", "Mausam check karne mein thodi dikkat aayi.")

def handle_good_night():
    speak("Good night Rajababu! Volume low kar rahi hoon. Kal milte hain!")
    arya_log.push("ARYA", "Good night Rajababu! Volume low kar rahi hoon. Kal milte hain!")
    subprocess.run(["termux-volume", "music", "3"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if "REMINDERS" in globals() and REMINDERS:
        speak(f"Yaad dilane ke liye, aapke {len(REMINDERS)} reminders set hain.")
    sys.exit(0)

def handle_work_mode():
    speak("Work mode on! Internet check karke 25 minute ka focus timer laga rahi hoon.")
    arya_log.push("ARYA", "Work mode on! Internet check karke 25 minute ka focus timer laga rahi hoon.")
    if "check_internet" in globals():
        check_internet()
    if "handle_focus_timer" in globals():
        handle_focus_timer("25")

def handle_youtube_play(query):
    song = re.sub(r".*(gaana bajao|youtube par chalao|play song|play|गाना बजाओ|यूट्यूब पर चलाओ)", "", query, flags=re.IGNORECASE).strip(" ,.:-")
    if not song:
        speak("Kaun sa gaana ya video chalana hai, Rajababu?")
        return
    speak(f"YouTube par {song} khol rahi hoon.")
    arya_log.push("ARYA", f"YouTube par {song} khol rahi hoon.")
    url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(song)}"
    subprocess.run(["termux-open-url", url])


ARYA_PIN = "1234"  # Aap ise apni pasand ke number se badal sakte hain

def verify_pin(query):
    if ARYA_PIN in query:
        return True
    speak("Security check: Kripya apna PIN boliye.")
    arya_log.push("ARYA", "Security check: Kripya apna PIN boliye.")
    try:
        # Listen once for PIN if available
        if "listen" in globals():
            ans = listen()
            if ans and ARYA_PIN in ans:
                return True
    except Exception:
        pass
    speak("Galat PIN! Access deny kar diya gaya hai.")
    arya_log.push("ARYA", "Galat PIN! Access deny kar diya gaya hai.")
    return False

def handle_sms_reader(otp_only=False):
    try:
        out = subprocess.run(["termux-sms-list", "-l", "3", "-t", "inbox"], capture_output=True, text=True, timeout=6).stdout
        msgs = json.loads(out) if out.strip() else []
        if not msgs:
            speak("Inbox mein koi naya message nahi mila.")
            arya_log.push("ARYA", "Inbox mein koi naya message nahi mila.")
            return
        if otp_only:
            for m in msgs:
                body = m.get("body", "")
                match = re.search(r"\b(\d{4,8})\b", body)
                if match and any(w in body.lower() for w in ["otp", "code", "verification", "pin", "password"]):
                    otp = match.group(1)
                    subprocess.run(["termux-clipboard-set", otp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    speak(f"Aapka OTP {otp} hai. Maine ise clipboard par copy kar diya hai.")
                    arya_log.push("ARYA", f"Aapka OTP {otp} hai. Maine ise clipboard par copy kar diya hai.")
                    return
            speak("Pichhle 3 messages mein koi OTP nahi mila.")
            arya_log.push("ARYA", "Pichhle 3 messages mein koi OTP nahi mila.")
        else:
            latest = msgs[0]
            sender = latest.get("number", "Unknown")
            body = latest.get("body", "").replace("\n", " ")[:160]
            speak(f"Aakhiri message {sender} se aaya hai: {body}")
            arya_log.push("ARYA", f"Aakhiri message {sender} se aaya hai: {body}")
    except Exception as e:
        print(f"SMS error: {e}")
        speak("SMS padhne mein dikkat aayi. Termux:API SMS permission check karein.")
        arya_log.push("ARYA", "SMS padhne mein dikkat aayi. Termux:API SMS permission check karein.")


def vibrate(ms=80):
    try:
        subprocess.run(["termux-vibrate", "-d", str(ms)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

def nightly_summary_monitor():
    last_sent_date = None
    while True:
        try:
            now = datetime.datetime.now()
            today = now.strftime("%Y-%m-%d")
            # Raat 10:00 PM (22:00) par automatic Telegram report
            if now.hour == 22 and now.minute == 0 and last_sent_date != today:
                total = get_total_expense() if "get_total_expense" in globals() else 0
                budget = 0
                if os.path.exists(BUDGET_FILE):
                    try:
                        budget = int(open(BUDGET_FILE, encoding="utf-8").read().strip() or 0)
                    except Exception:
                        budget = 0
                rem = max(0, budget - total) if budget else "Set nahi"
                rem_count = len(REMINDERS) if "REMINDERS" in globals() else 0
                diary_count = 0
                if "DIARY_FILE" in globals() and os.path.exists(DIARY_FILE):
                    with open(DIARY_FILE, encoding="utf-8") as f:
                        diary_count = len([ln for ln in f if today in ln])
                msg = (
                    f"📊 *Arya Nightly Report ({today})*\n"
                    f"• Total Kharcha: Rs. {total}\n"
                    f"• Bacha hua Budget: {rem}\n"
                    f"• Active Reminders: {rem_count}\n"
                    f"• Aaj ki Diary Entries: {diary_count}"
                )
                if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
                    ru = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&parse_mode=Markdown&text={urllib.parse.quote(msg)}"
                    urllib.request.urlopen(ru, timeout=8)
                vibrate(150)
                last_sent_date = today
        except Exception:
            pass
        time.sleep(30)


def ask_backup_ai(user_text):
    groq_key = os.environ.get("GROQ_API_KEY", "")
    or_key = os.environ.get("OPENROUTER_API_KEY", "")
    # 1. Try Groq first (ultra fast)
    if groq_key:
        try:
            req = urllib.request.Request(
                "https://api.groq.com/openai/v1/chat/completions",
                data=json.dumps({
                    "model": "llama-3.3-70b-versatile",
                    "messages": [{"role": "user", "content": user_text}],
                    "max_tokens": 300
                }).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {groq_key}",
                    "Content-Type": "application/json"
                }
            )
            res = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
            return res["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print("Groq fallback error:", e)
    # 2. Try OpenRouter next
    if or_key:
        try:
            req = urllib.request.Request(
                "https://openrouter.ai/api/v1/chat/completions",
                data=json.dumps({
                    "model": "deepseek/deepseek-chat",
                    "messages": [{"role": "user", "content": user_text}],
                    "max_tokens": 300
                }).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {or_key}",
                    "Content-Type": "application/json"
                }
            )
            res = json.loads(urllib.request.urlopen(req, timeout=12).read().decode("utf-8"))
            return res["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print("OpenRouter fallback error:", e)
    return None


def send_code_backup_telegram():
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        speak("Telegram Bot Token ya Chat ID set nahi hai.")
        arya_log.push("ARYA", "Telegram Bot Token ya Chat ID set nahi hai.")
        return
    try:
        speak("Aapki assistant file Telegram par backup ke liye bhej rahi hoon.")
        arya_log.push("ARYA", "Aapki assistant file Telegram par backup ke liye bhej rahi hoon.")
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendDocument"
        res = subprocess.run([
            "curl", "-s", "-X", "POST", url,
            "-F", f"chat_id={TELEGRAM_CHAT_ID}",
            "-F", f"caption=Arya Code Backup ({ts})",
            "-F", f"document=@{os.path.expanduser('~/assistant.py')}"
        ], capture_output=True, text=True, timeout=20)
        if '"ok":true' in res.stdout:
            speak("Backup Telegram par successfully bhej diya gaya hai!")
            arya_log.push("ARYA", "Backup Telegram par successfully bhej diya gaya hai!")
        else:
            print("Telegram backup error:", res.stdout)
            speak("Backup bhejne mein dikkat aayi.")
            arya_log.push("ARYA", "Backup bhejne mein dikkat aayi.")
    except Exception as e:
        print("Backup exception:", e)
        speak("Backup send karne mein error aaya.")
        arya_log.push("ARYA", "Backup send karne mein error aaya.")


def handle_news(limit=3):
    speak("Aaj ki taaza khabrein bata rahi hoon.")
    arya_log.push("ARYA", "Aaj ki taaza khabrein bata rahi hoon.")
    try:
        url = "https://news.google.com/rss?hl=hi&gl=IN&ceid=IN:hi"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        xml_data = urllib.request.urlopen(req, timeout=10).read()
        root = ET.fromstring(xml_data)
        titles = []
        for item in root.findall("./channel/item")[:limit]:
            t = item.findtext("title", "")
            # Source name hata kar sirf clean headline rakhein
            if " - " in t:
                t = t.rsplit(" - ", 1)[0]
            if t:
                titles.append(t.strip())
        if titles:
            speak(f"Aaj ki top {len(titles)} khabrein hain: " + ". ".join(titles))
            arya_log.push("ARYA", f"Aaj ki top {len(titles)} khabrein hain: " + ". ".join(titles))
        else:
            speak("Abhi news headlines nahi mil payi.")
            arya_log.push("ARYA", "Abhi news headlines nahi mil payi.")
    except Exception as e:
        print("News RSS error:", e)
        speak("News check karne mein thodi dikkat aayi.")
        arya_log.push("ARYA", "News check karne mein thodi dikkat aayi.")

def handle_good_morning():
    now = datetime.datetime.now()
    dt_str = now.strftime("%A, %d %B %Y")
    tm_str = now.strftime("%I:%M %p")
    speak(f"Good morning Rajababu! Aaj {dt_str} hai aur abhi {tm_str} baj rahe hain.")
    arya_log.push("ARYA", f"Good morning Rajababu! Aaj {dt_str} hai aur abhi {tm_str} baj rahe hain.")
    # Battery status
    try:
        bat_out = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=15).stdout
        bat = json.loads(bat_out) if bat_out.strip() else {}
        if "percentage" in bat:
            speak(f"Aapke phone ki battery {bat['percentage']} percent hai.")
            arya_log.push("ARYA", f"Aapke phone ki battery {bat['percentage']} percent hai.")
    except Exception:
        pass
    try:
        handle_news(limit=3)
    except Exception:
        pass
    try:
        import arya_features as af
        n_txt = af.read_notifications()
        if n_txt:
            speak(f"Notifications summary: {n_txt[:220]}")
            arya_log.push("ARYA", f"Notifications summary: {n_txt[:220]}")
    except Exception:
        pass
    # Weather briefing
    if "handle_weather" in globals():
        handle_weather()
    # Reminders count
    if "REMINDERS" in globals() and REMINDERS:
        speak(f"Aapke {len(REMINDERS)} reminders set hain.")
        arya_log.push("ARYA", f"Aapke {len(REMINDERS)} reminders set hain.")
    # Top 3 Live News
    handle_news(limit=3)


def sync_expense_to_supabase(item, amount):
    import os, json, urllib.request, datetime
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    if not url or not key:
        return False
    try:
        payload = {
            "item": item,
            "amount": amount
        }
        headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json"
        }
        endpoint = f"{url.rstrip('/')}/rest/v1/arya_expenses"
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers
        )
        urllib.request.urlopen(req, timeout=10)
        return True
    except Exception as e:
        print("Supabase sync error:", e)
        return False

def show_dashboard():
    os.system("clear")
    try:
        b = json.loads(subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=2).stdout).get("percentage", "?")
    except Exception:
        b = "?"
    tg = "[92mONLINE[0m" if (TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID) else "[91mOFF[0m"
    tm = datetime.datetime.now().strftime("%I:%M %p")
    print("[95m╔══════════════════════════════════════════╗[0m")
    print("[95m║[0m  [1;96m✦  A R Y A   A I   P R O   v2.0  ✦[0m      [95m║[0m")
    print("[95m╠══════════════════════════════════════════╣[0m")
    print(f"[95m║[0m  [93mMode     :[0m {current_mode.upper():<12}  [93mTime :[0m {tm:<8} [95m║[0m")
    print(f"[95m║[0m  [93mBattery  :[0m {str(b)+'%':<12}  [93mTG   :[0m {tg:<17} [95m║[0m")
    print(f"[95m║[0m  [93mExpense  :[0m Rs. {get_total_expense()} / Budget: Rs. {get_budget():<7} [95m║[0m")
    print("[95m╚══════════════════════════════════════════╝[0m")
    print()

def handle_vision(query):
    fn = os.path.expanduser(f"~/arya_vision_{int(time.time())}.jpg")
    speak("Dekh rahi hoon, camera stable rakhna Rajababu.")
    try:
        subprocess.run(["termux-camera-photo", "-c", "0", fn], timeout=10)
        if not os.path.exists(fn):
            speak("Photo capture nahi ho payi.")
            arya_log.push("ARYA", "Photo capture nahi ho payi.")
            return
        with open(fn, "rb") as f:
            img_bytes = f.read()
        from google.genai import types
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                f"Is photo mein kya hai? User ka sawaal: {query}. Chhota (1-2 line) aur natural Hindi/Hinglish jawab do."
            ]
        )
        os.remove(fn)
        speak(response.text.strip())
        arya_log.push("ARYA", response.text.strip())
    except Exception as e:
        print(f"Vision error: {e}")
        if os.path.exists(fn):
            os.remove(fn)
        speak("Photo samajhne mein thodi dikkat aayi.")
        arya_log.push("ARYA", "Photo samajhne mein thodi dikkat aayi.")

def handle_reminder(query):
    m = re.search(r"(\d{1,2}):(\d{2})", query)
    if not m:
        speak("Reminder ke liye sahi time boliye, jaise 06:30.")
        return
    hh, mm = int(m.group(1)), int(m.group(2))
    t_str = f"{hh:02d}:{mm:02d}"
    msg = clean_query(query, ["reminder", "yaad", "dilana", "baje", "alarm", "set", "karo", "रिमाइंडर", "याद", "दिलाना"])
    msg = re.sub(r"\d{1,2}:\d{2}", "", msg).strip() or "Aapka scheduled kaam"
    REMINDERS.append((t_str, msg))
    speak(f"{t_str} ke liye reminder set kar diya: {msg}")
    arya_log.push("ARYA", f"{t_str} ke liye reminder set kar diya: {msg}")

def reminder_monitor():
    while True:
        now_str = datetime.datetime.now().strftime("%H:%M")
        for item in list(REMINDERS):
            if item[0] == now_str:
                speak(f"Rajababu! Reminder hai: {item[1]}")
                arya_log.push("ARYA", f"Rajababu! Reminder hai: {item[1]}")
                REMINDERS.remove(item)
        time.sleep(30)

def handle_hisab_report():
    total = get_total_expense()
    budget = get_budget()
    rem = budget - total if budget > 0 else 0
    msg = f"Hisab Report: Total kharcha {total} rupaye hai."
    if budget > 0:
        msg += f" Budget {budget} mein se {rem} rupaye bache hain."
    speak(msg)
    arya_log.push("ARYA", msg)
    if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID:
        try:
            ru = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={TELEGRAM_CHAT_ID}&text={urllib.parse.quote(msg)}"
            urllib.request.urlopen(ru, timeout=8)
        except Exception:
            pass

def handle_notes(query, low):
    if any(w in low for w in ["padho", "sunao", "batao", "read", "show", "kya hai"]):
        if not os.path.exists(NOTES_FILE):
            speak("Abhi koi note save nahi hai, Rajababu.")
            return
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            speak("Notes file khali hai.")
            arya_log.push("ARYA", "Notes file khali hai.")
        else:
            speak("Aapke aakhiri notes hain: " + ". ".join(content.splitlines()[-3:]))
            arya_log.push("ARYA", "Aapke aakhiri notes hain: " + ". ".join(content.splitlines()[-3:]))
    else:
        note_text = clean_query(query)
        if not note_text:
            speak("Kya note save karun, Rajababu?")
            return
        stamp = datetime.datetime.now().strftime("%d-%m %I:%M %p")
        with open(NOTES_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{stamp}] {note_text}\n")
        speak(f"Note save kar liya: {note_text}")
        arya_log.push("ARYA", f"Note save kar liya: {note_text}")

def handle_clipboard(low):
    try:
        res = subprocess.run(["termux-clipboard-get"], capture_output=True, text=True, timeout=15)
        clip = res.stdout.strip()
        if not clip:
            speak("Clipboard khali hai.")
            arya_log.push("ARYA", "Clipboard khali hai.")
            return
        if any(w in low for w in ["explain", "samjhao", "short", "bhojpuri", "translate", "anuvad", "hindi"]):
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"User instruction: {low}. Text: {clip}. Short (1-2 line) mein jawab do."
            )
            speak(response.text.strip())
            arya_log.push("ARYA", response.text.strip())
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=f"Ise natural Hindi mein translate karo (sirf translation do): {clip}"
            )
            speak(response.text)
            arya_log.push("ARYA", response.text)
        else:
            speak(f"Clipboard mein likha hai: {clip[:200]}")
            arya_log.push("ARYA", f"Clipboard mein likha hai: {clip[:200]}")
    except Exception as e:
        print(f"Clipboard error: {e}")
        speak("Clipboard nahi padh pa rahi.")
        arya_log.push("ARYA", "Clipboard nahi padh pa rahi.")

def get_mode_instruction():
    if current_mode == "gutter":
        return "Abhi GUTTER MODE (full desi savage/roast/bakchod dost mode) ON hai. Halki-phulki masti, desi roast aur bold witty Andaaz mein jawab do (safe raho, koi harmful/hate speech nahi). "
    elif current_mode == "girlfriend":
        return "Abhi GIRLFRIEND MODE ON hai. Tum Rajababu ki sweet, caring, playful aur romantic girlfriend ki tarah baat kar rahi ho. Pyar se 'jaan', 'baby', ya 'Rajababu' bulao. "
    elif current_mode == "funny":
        return "Abhi FUNNY MODE ON hai. Har jawab mein mazaak aur comedy rakho. "
    elif current_mode == "serious":
        return "Abhi SERIOUS MODE ON hai. Seedha, short, smart aur professional jawab do. "
    return "Jawab natural, friendly aur female tone mein do. "

def ask_gemini(user_text):
    # RAJ_CREATOR_CHECK
    _q = str(user_text).lower()
    if any(k in _q for k in ["kisne banaya", "tumhe kisne", "tumko kisne", "creator", "developer", "kaun banaya"]):
        import random as _rnd
        _ans = _rnd.choice([
            "Mujhe kisi company ne nahi, balki ek genius developer, Rajababu Kumar ne banaya hai. Main unki khud ki creation hoon!",
            "Mujhe Rajababu Kumar ne code kiya hai. Baaki sab market mein copy hain, main original hoon!",
            "Main Rajababu Kumar ki personal AI hoon. Unke code aur ideas se bani, sirf unhi ke liye."
        ])
        speak(_ans)
        return _ans
    global chat_history
    chat_history.append(f"Rajababu: {user_text}")
    if len(chat_history) > 20:
        chat_history = chat_history[-20:]
    context = "\n".join(chat_history[-10:])
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=(
                f"Tumhara naam Arya hai aur user ka naam Rajababu hai. "
                f"{get_mode_instruction()}"
                "Jawab chhota (1-2 lines) rakho aur bilkul bhi emoji mat use karo. "
                "Agar user kisi cheez ka translation ya kisi topic ki jankari maange to direct jawab do.\n\n"
                f"Pichli baatein:\n{context}\nArya:"
            )
        )
        reply = response.text.strip()
        chat_history.append(f"Arya: {reply}")
        save_memory(chat_history)
        speak(reply)
        arya_log.push("ARYA", reply)
    except Exception as e:
        print(f"API Error: {e}")
        fb = ask_backup_ai(user_text) if "ask_backup_ai" in globals() else None
        if fb:
            speak(fb)
            arya_log.push("ARYA", fb)
        else:
            speak("Server par abhi thoda load hai, ek second baad phir try karein.")


# ==================== ARYA TERMUX PRO ADDONS ====================
def morning_briefing_monitor():
    """Roz subah 07:00 AM par automatic Good Morning bolega"""
    last_date = None
    while True:
        try:
            now = datetime.datetime.now()
            today = now.strftime("%Y-%m-%d")
            if now.hour == 7 and now.minute == 0 and last_date != today:
                last_date = today
                if "handle_good_morning" in globals():
                    handle_good_morning()
        except Exception:
            pass
        time.sleep(30)

def handle_screen_reader(query="Is screen par kya likha hai?"):
    """Screenshot lekar Gemini Vision se Hindi mein padh kar batata hai"""
    fn = os.path.expanduser(f"~/arya_screen_{int(time.time())}.png")
    speak("Screen scan kar rahi hoon, ek second rukiye.")
    try:
        # Android screencap (Termux par adb/root ke bina kabhi-kabhi fail hota hai)
        res = subprocess.run(["screencap", "-p", fn], capture_output=True, text=True, timeout=8)
        if not os.path.exists(fn) or os.path.getsize(fn) == 0:
            speak("Screen capture nahi ho paya. Android security ki wajah se bina root ya Shizuku ke screencap block ho sakta hai.")
            arya_log.push("ARYA", "Screen capture nahi ho paya. Android security ki wajah se bina root ya Shizuku ke screencap block ho sakta hai.")
            return
        with open(fn, "rb") as f:
            img_bytes = f.read()
        from google.genai import types
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type="image/png"),
                f"Is mobile screenshot mein kya likha hai? User ka sawaal: {query}. Chhota (2-3 lines) Hindi/Hinglish mein samjhao."
            ]
        )
        os.remove(fn)
        speak(response.text.strip())
        arya_log.push("ARYA", response.text.strip())
    except Exception as e:
        print("Screen OCR error:", e)
        if os.path.exists(fn):
            os.remove(fn)
        speak("Screen padhne mein dikkat aayi.")
        arya_log.push("ARYA", "Screen padhne mein dikkat aayi.")

def handle_system_controls(low):
    """Bluetooth, Hotspot, aur DND settings kholne / toggle karne ke liye"""
    if "hotspot" in low or "हॉटस्पॉट" in low:
        speak("Hotspot settings khol rahi hoon.")
        arya_log.push("ARYA", "Hotspot settings khol rahi hoon.")
        subprocess.run(["am", "start", "-n", "com.android.settings/.TetherSettings"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    elif "bluetooth" in low or "ब्लूटूथ" in low:
        speak("Bluetooth settings khol rahi hoon.")
        arya_log.push("ARYA", "Bluetooth settings khol rahi hoon.")
        subprocess.run(["am", "start", "-a", "android.settings.BLUETOOTH_SETTINGS"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    elif "dnd" in low or "do not disturb" in low or "silent" in low or "डिस्टर्ब" in low:
        speak("Do Not Disturb settings khol rahi hoon.")
        arya_log.push("ARYA", "Do Not Disturb settings khol rahi hoon.")
        subprocess.run(["am", "start", "-a", "android.settings.ZEN_MODE_SETTINGS"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    return False
# ==================== END ARYA TERMUX PRO ADDONS ====================


# ==================== ARYA ULTRA PRO ADDONS ====================
VOICE_NOTES_FILE = os.path.expanduser("~/arya_notes.txt")
translator_mode = False

def handle_voice_note(query, low):
    """Voice Note record/save karke baad mein sunata hai"""
    if any(w in low for w in ["pichli recording", "last note", "last recording", "aakhiri note", "पिछली रिकॉर्डिंग"]):
        if not os.path.exists(VOICE_NOTES_FILE):
            speak("Abhi koi voice note save nahi hai.")
            arya_log.push("ARYA", "Abhi koi voice note save nahi hai.")
            return
        with open(VOICE_NOTES_FILE, "r", encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip()]
        if lines:
            speak("Aakhiri recording mein aapne kaha tha: " + lines[-1])
            arya_log.push("ARYA", "Aakhiri recording mein aapne kaha tha: " + lines[-1])
        else:
            speak("Notes file abhi khali hai.")
            arya_log.push("ARYA", "Notes file abhi khali hai.")
        return

    # Record aur transcribe karein (10 second ka simple speech capture)
    speak("Voice note ke liye boliye, main record kar rahi hoon.")
    txt = listen(active=True)
    if txt:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(VOICE_NOTES_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {txt}\n")
        speak("Voice note text mein save ho gaya: " + txt)
        arya_log.push("ARYA", "Voice note text mein save ho gaya: " + txt)
    else:
        speak("Awaaz clear nahi aayi, dubara try karein.")

def handle_smart_doc_reader(query):
    """Termux storage ya camera se PDF/Photo padh kar summary deta hai"""
    speak("Document ya notes ki photo kheench rahi hoon, page saamne rakhein.")
    fn = os.path.expanduser(f"~/arya_doc_{int(time.time())}.jpg")
    try:
        subprocess.run(["termux-camera-photo", "-c", "0", fn], timeout=10)
        if not os.path.exists(fn):
            speak("Photo nahi khinch payi.")
            arya_log.push("ARYA", "Photo nahi khinch payi.")
            return
        with open(fn, "rb") as f:
            img_bytes = f.read()
        from google.genai import types
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                f"Is document/photo ko dhyan se padho. User instruction: {query}. Zaroori points ya short summary (2-3 line) Hindi/Hinglish mein batao."
            ]
        )
        os.remove(fn)
        speak(response.text.strip())
        arya_log.push("ARYA", response.text.strip())
    except Exception as e:
        print("Doc reader error:", e)
        if os.path.exists(fn):
            os.remove(fn)
        speak("Document padhne mein dikkat aayi.")
        arya_log.push("ARYA", "Document padhne mein dikkat aayi.")

def handle_receipt_scanner():
    """Bill ki photo kheench kar item & amount nikaalta hai aur arya_cloud mein add karta hai"""
    speak("Bill ya receipt ki photo kheench rahi hoon, camera stable rakhein.")
    fn = os.path.expanduser(f"~/arya_bill_{int(time.time())}.jpg")
    try:
        subprocess.run(["termux-camera-photo", "-c", "0", fn], timeout=10)
        if not os.path.exists(fn):
            speak("Receipt ki photo nahi mil payi.")
            arya_log.push("ARYA", "Receipt ki photo nahi mil payi.")
            return
        with open(fn, "rb") as f:
            img_bytes = f.read()
        from google.genai import types
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=[
                types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                "Is bill ya payment screenshot mein se TOTAL amount (sirf number) aur main item/shop name nikalo. "
                "Reply SIRF is JSON format mein do: {\"item\": \"Chai\", \"amount\": 20}. Agar na mile to amount 0 do."
            ]
        )
        os.remove(fn)
        raw = response.text.strip()
        m = re.search(r"\{.*?\}", raw, re.DOTALL)
        if not m:
            speak("Bill se amount samajh nahi aaya.")
            arya_log.push("ARYA", "Bill se amount samajh nahi aaya.")
            return
        info = json.loads(m.group(0))
        item = str(info.get("item", "Bill Item")).strip()
        amount = float(info.get("amount", 0))
        if amount > 0:
            ok, reply = arya_cloud.add_expense(item, amount)
            speak(f"Receipt scan ho gayi! {reply}")
            arya_log.push("ARYA", f"Receipt scan ho gayi! {reply}")
        else:
            speak("Is photo mein valid total amount nahi mila.")
            arya_log.push("ARYA", "Is photo mein valid total amount nahi mila.")
    except Exception as e:
        print("Receipt scan error:", e)
        if os.path.exists(fn):
            os.remove(fn)
        speak("Receipt scan karne mein dikkat aayi.")
        arya_log.push("ARYA", "Receipt scan karne mein dikkat aayi.")

def handle_macros(low):
    """Ek shabd mein kai kaam: Good Night aur Gaming Mode"""
    if any(w in low for w in ["good night", "shubh ratri", "गुड नाइट", "शुभ रात्रि"]):
        speak("Good night Rajababu! Volume aur brightness kam kar rahi hoon, music band kar rahi hoon.")
        stop_background_music(silent=True)
        subprocess.run(["termux-volume", "music", "2"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-brightness", "25"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if "REMINDERS" in globals() and REMINDERS:
            speak(f"Kal ke liye {len(REMINDERS)} reminder set hain.")
            arya_log.push("ARYA", f"Kal ke liye {len(REMINDERS)} reminder set hain.")
        speak("Ab main sleep mode mein ja rahi hoon.")
        arya_log.push("ARYA", "Ab main sleep mode mein ja rahi hoon.")
        return "sleep"
    elif any(w in low for w in ["gaming mode", "free fire mode", "गेमिंग मोड"]):
        speak("Gaming Mode ON! DND settings khol rahi hoon aur Free Fire start kar rahi hoon.")
        arya_log.push("ARYA", "Gaming Mode ON! DND settings khol rahi hoon aur Free Fire start kar rahi hoon.")
        subprocess.run(["termux-volume", "music", "13"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["am", "start", "-a", "android.settings.ZEN_MODE_SETTINGS"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["monkey", "-p", "com.dts.freefireth", "-c", "android.intent.category.LAUNCHER", "1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return "done"
    return None

def handle_live_interpreter(user_text):
    """Hindi <-> English live translation"""
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=(
                "If the text is in Hindi/Hinglish, translate it to natural English. "
                "If the text is in English, translate it to natural Hindi. "
                f"Output ONLY the translation: {user_text}"
            )
        )
        speak(response.text.strip())
        arya_log.push("ARYA", response.text.strip())
    except Exception as e:
        print("Translate error:", e)
        speak("Translate karne mein dikkat aayi.")
        arya_log.push("ARYA", "Translate karne mein dikkat aayi.")
# ==================== END ARYA ULTRA PRO ADDONS ====================

def main():
    try:
        _mon = arya_monitor.ProactiveMonitor(speak, interval=45)
        _mon.start()
    except Exception as _e:
        print(f"[MONITOR WARN] {_e}")
    arya_monitor.start_monitor(speak, interval=30)
    arya_hud.start_hud(5000)
    ultra.start_battery_monitor(speak)
    global USE_ELEVENLABS
    global current_mode
    global translator_mode
    subprocess.run(["termux-wake-lock"])
    threading.Thread(target=battery_monitor, daemon=True).start()
    show_dashboard()
    threading.Thread(target=telegram_loop, daemon=True).start()
    threading.Thread(target=_refresh_news_bg, daemon=True).start()
    threading.Thread(target=morning_briefing_monitor, daemon=True).start()

    speak("Main Arya hoon")
    arya_log.push("ARYA", "Main Arya hoon")
    active_until = time.time() + 30

    try:
        while True:
            is_active = time.time() < active_until
            user_text = listen(active=is_active)
            _off = arya_offline.offline_reply(user_text) if user_text else None
            if _off:
                print("ARYA: " + _off)
                speak(_off)
                continue
            if user_text and any(k in user_text.lower() for k in ["script banao", "code likho", "auto code", "python script", "program banao"]):
                speak("Thik hai Rajababu, code likh kar test kar rahi hoon.")
                _code_ans = arya_coder.auto_code(user_text)
                print("ARYA: " + _code_ans)
                speak(_code_ans[:180])
                continue
            if user_text and LAST_SPOKEN:
                _u = [w for w in user_text.lower().split() if len(w) > 2]
                if _u and sum(1 for w in _u if w in LAST_SPOKEN) / len(_u) >= 0.6:
                    print(f"[ECHO IGNORED] {user_text}")
                    continue

            if user_text: arya_log.push("YOU", user_text)
            if user_text and any(k in user_text.lower() for k in ["ye kya hai", "yeh kya hai", "camera", "photo dekho", "saamne kya hai", "read photo"]):
                _vis_ans = arya_vision.analyze_camera(user_text)
                print("ARYA: " + _vis_ans)
                speak(_vis_ans)
                arya_log.push("ARYA", _vis_ans)
                continue
            if user_text and any(k in user_text.lower() for k in ["notification", "naya message", "messages padho", "kisne call"]):
                _kw = "whatsapp" if "whatsapp" in user_text.lower() else None
                _not_ans = arya_notify.read_notifications(_kw)
                print("ARYA: " + _not_ans)
                speak(_not_ans)
                arya_log.push("ARYA", _not_ans)
                continue
            if user_text:
                _act_ans = arya_actions.handle_all(user_text)
                if _act_ans:
                    print("ARYA: " + _act_ans)
                    speak(_act_ans)
                    arya_log.push("ARYA", _act_ans)
                    continue
            if user_text and any(k in user_text.lower() for k in ["song", "gaana", "gana", "music", "chala", "play", "dusra", "doosra", "next", "change", "agla"]):
                q = user_text.lower()
                for w in ["youtube kholo", "youtube", "usmein", "usme", "kholo", "play", "karo", "chala", "banao", "sunao", "arya", "hey"]:
                    q = q.replace(w, "")
                q = q.strip() or "hindi song"
                ans = arya_music.play_youtube_song(user_text)
                print(f"ARYA: {ans}")
                speak(ans)
                arya_log.push("ARYA", ans)
                continue
            if not user_text:
                continue

            vibrate(60)
            print(f"Aap: {user_text}")
            log_chat("Aap", user_text)
            low = user_text.lower()

            if any(w in low for w in ["exit", "band ho", "tum off", "so jao", "bye", "अलविदा"]) or ("band karo" in low and "torch" not in low and "light" not in low and "mode" not in low and "gaana" not in low and "music" not in low):
                stop_background_music()
                speak("Theek hai Rajababu, band kar rahi hoon. Bye!")
                break

            has_wake = any(w in low for w in WAKE_WORDS)
            if not is_active and not has_wake:
                print("[Sleep mode: 'Arya' nahi mila, ignore kar rahi hoon]")
                continue

            active_until = time.time() + 30

            # 0. Mood / Mode Switching
            if "gutter" in low or "गटर" in low or "roast mode" in low or "savage" in low:
                current_mode = "gutter"
                speak("Gutter mode ON ho gaya! Ab batao Rajababu, kiski band bajani hai?")
            elif any(w in low for w in ["girlfriend mode", "gf mode", "gf mod", "girlfriend mod", "gf", "girlfriend", "गर्लफ्रेंड", "romantic mode"]):
                current_mode = "girlfriend"
                speak("Girlfriend mode ON ho gaya! Aao jaan, batao aaj ka din kaisa raha?")
            elif "funny mode" in low or "comedy mode" in low:
                current_mode = "funny"
                speak("Funny mode ON! Ab hansi nahi rukegi.")
                arya_log.push("ARYA", "Funny mode ON! Ab hansi nahi rukegi.")
            elif "serious mode" in low:
                current_mode = "serious"
                speak("Serious mode ON. Boliye kya kaam hai.")
                arya_log.push("ARYA", "Serious mode ON. Boliye kya kaam hai.")
            elif "normal mode" in low:
                current_mode = "normal"
                speak("Normal mode par wapas aa gayi hoon.")
                arya_log.push("ARYA", "Normal mode par wapas aa gayi hoon.")
            # 1. Study / Work Mode Shortcut
            elif any(w in low for w in ["study mode", "work mode", "padhai mode", "kaam ka mode"]):
                current_mode = "serious"
                subprocess.run(["termux-brightness", "140"])
                speak("Study aur work mode ON. Brightness normal kar di aur serious mode active hai.")
                arya_log.push("ARYA", "Study aur work mode ON. Brightness normal kar di aur serious mode active hai.")
            # 2. Good Morning Routine
            elif any(w in low for w in ["good morning", "suprabhat", "गुड मॉर्निंग"]):
                handle_good_morning()
            # 3. Stop Background Music
            elif any(w in low for w in ["gaana roko", "music band", "stop music", "gaana band", "song stop", "गाना रोको"]):
                stop_background_music()
            # 4. Wi-Fi & IP Info
            elif any(w in low for w in ["ip address", "wifi", "wi-fi", "वाई-फाई", "आईपी"]):
                handle_wifi_info()
            # 5. Torch / Flashlight
            elif any(w in low for w in ["torch", "flashlight", "टॉर्च", "light"]):
                handle_torch(low)
            # 6. Battery
            elif any(w in low for w in ["battery", "बैटरी", "charge"]):
                handle_battery()
            elif any(k in low for k in ["mere samne kya hai", "saamne kya hai", "camera se dekho", "ye kya hai", "photo dekh"]):
                speak("Dekh rahi hoon, ek second...")
                speak(mega.analyze_camera_vision())
                arya_log.push("ARYA", mega.analyze_camera_vision())
                continue
            elif "note likho" in low or "note save" in low:
                _nt = low.replace("note likho", "").replace("note save", "").strip()
                speak(mega.save_smart_note(_nt if _nt else user_text))
                arya_log.push("ARYA", mega.save_smart_note(_nt if _nt else user_text))
                continue
            elif any(k in low for k in ["notes batao", "aaj ke notes", "note padho"]):
                speak(mega.read_notes_summary())
                arya_log.push("ARYA", mega.read_notes_summary())
                continue
            elif "clipboard translate" in low:
                speak(mega.read_or_translate_clipboard(translate=True))
                arya_log.push("ARYA", mega.read_or_translate_clipboard(translate=True))
                continue
            elif "clipboard" in low:
                speak(mega.read_or_translate_clipboard(translate=False))
                arya_log.push("ARYA", mega.read_or_translate_clipboard(translate=False))
                continue
            elif "good night" in low or "shanti mode" in low or "sone ja raha" in low:
                speak(mega.good_night_routine())
                arya_log.push("ARYA", mega.good_night_routine())
                continue
            elif any(k in low for k in ["zip backup", "full backup", "telegram backup"]):
                speak(master.create_and_send_zip_backup())
                arya_log.push("ARYA", master.create_and_send_zip_backup())
                continue
            elif any(k in low for k in ["story sunao", "kahani sunao", "sci fi story"]):
                speak(master.tell_scifi_story())
                arya_log.push("ARYA", master.tell_scifi_story())
                continue
            elif any(k in low for k in ["quiz mode", "quiz poocho", "sawal poocho"]):
                speak(master.ask_tech_quiz())
                arya_log.push("ARYA", master.ask_tech_quiz())
                continue
            elif master.resolve_alias(low):
                speak(master.resolve_alias(low))
                arya_log.push("ARYA", master.resolve_alias(low))
                continue
            elif any(k in low for k in ["chup ho jao", "sleep mode", "quiet mode"]):
                speak("Theek hai, 60 second ke liye chup hoon.")
                time.sleep(60)
                continue
            elif any(k in low for k in ["mausam", "weather", "barish"]):
                speak(smart.get_live_weather())
                arya_log.push("ARYA", smart.get_live_weather())
                continue
            elif any(k in low for k in ["total kharcha", "kitna kharcha", "expense total"]):
                speak(smart.get_total_expenses())
                arya_log.push("ARYA", smart.get_total_expenses())
                continue
            elif any(k in low for k in ["rupaye", "kharcha add", "expense add"]):
                speak(smart.add_smart_expense(low))
                arya_log.push("ARYA", smart.add_smart_expense(low))
                continue
            elif "memory clear" in low or "bhool jao" in low:
                speak(arya_ai.clear_memory())
                arya_log.push("ARYA", arya_ai.clear_memory())
                continue
            elif "gaming mode" in low or "game mode" in low:
                speak(app_pack.enable_gaming_mode())
                arya_log.push("ARYA", app_pack.enable_gaming_mode())
                continue
            elif any(k in low for k in ["kholo", "open "]) and any(a in low for a in ["free fire", "freefire", "whatsapp", "instagram", "chrome", "telegram", "camera", "youtube"]):
                speak(ultra.smart_open_app(low))
                arya_log.push("ARYA", ultra.smart_open_app(low))
                continue
            elif any(k in low for k in ["jarvis mode", "gamer mode", "dost mode", "desi mode"]):
                speak(ultra.set_persona(low))
                arya_log.push("ARYA", ultra.set_persona(low))
                continue
            elif "yaad dila" in low or "reminder" in low:
                import re as _re
                _m = _re.search(r"(\d+)", low)
                _mins = int(_m.group(1)) if _m else 5
                speak(app_pack.set_smart_reminder(_mins, user_text, speak))
            # 7. Volume
            elif any(w in low for w in ["volume", "awaaz", "sound", "वॉल्यूम"]):
                handle_volume(low)
            # 8. Brightness
            elif any(w in low for w in ["brightness", "ब्राइटनेस", "roshni"]):
                handle_brightness(low)
            # 9. Timer
            elif "timer" in low or "टाइमर" in low or "alarm" in low:
                handle_timer(user_text)
            # 10. Call / Contact
            elif any(w in low for w in ["call", "कॉल", "dial"]):
                handle_call(user_text)
            # 11. SMS (Send & Read)
            elif any(w in low for w in ["sms bhejo", "message bhejo", "send sms", "मैसेज भेजो"]):
                handle_send_sms(user_text)
            elif any(w in low for w in ["sms", "message padho", "aakhiri message"]):
                handle_sms()
            # 12. Location
            elif any(w in low for w in ["location", "kahan hoon", "लोकेशन"]):
                handle_location()
            # 12a. Screen Reader (OCR) & System Controls (Hotspot / Bluetooth / DND)
            if any(w in low for w in ["screen par kya hai", "screen padho", "screenshot scan", "स्क्रीन पर क्या है", "स्क्रीन पढ़ो"]):
                handle_screen_reader(user_text)
                continue
            elif handle_system_controls(low):
                continue
            # 12b. Vision Mode (Camera se dekh kar batana)
            elif any(w in low for w in ["vision mode", "vision", "we can mode", "we cam", "विज़न", "dekho", "samne kya hai", "kya dikh raha", "scan karo", "देखो", "सामने क्या है"]):
                handle_vision(user_text)
            # 12c. Scheduled Reminder
            elif any(w in low for w in ["reminder", "yaad dilana", "रिमाइंडर", "याद दिलाना"]):
                handle_reminder(user_text)
            # 12d. Hisab Report
            elif any(w in low for w in ["hisab report", "monthly report", "kharcha report", "हिसाब रिपोर्ट"]):
                handle_hisab_report()
            # 13. Camera / Selfie
            elif any(w in low for w in ["selfie", "photo", "camera", "सेल्फी", "फोटो"]):
                handle_camera(low)
            # 14. Time / Date
            elif any(w in low for w in ["time", "samay", "kitne baje", "baje", "date", "tarikh", "din"]):
                tell_time_date(low)
            # 15. Weather
            elif any(w in low for w in ["weather", "mausam", "मौसम", "temperature", "barish"]):
                get_weather()
            # 16. News
            elif any(w in low for w in ["news", "khabar", "समाचार", "headlines"]):
                get_news()
            elif any(w in low for w in ["hisab","kharcha","rupaye","rupees","expense","हिसाब","खर्चा","रुपये"]):
                handle_expense(user_text, low)
            # 17. Notes
            elif any(w in low for w in ["note", "नोट", "yaad rakhna", "remember"]):
                handle_notes(user_text, low)
            # 18. Clipboard / Translate
            elif any(w in low for w in ["clipboard", "copy kiya", "translate", "anuvad"]):
                handle_clipboard(low)
            # 19. Apps
            elif any(w in low for w in ["whatsapp", "व्हाट्सएप", "what's app"]):
                speak("WhatsApp khol rahi hoon.")
                arya_log.push("ARYA", "WhatsApp khol rahi hoon.")
                subprocess.run(["termux-open-url", "whatsapp://send"])
                input("\n[WhatsApp khul gaya... Dobara sunne ke liye Enter dabayein] ")
            elif "instagram" in low or "insta" in low:
                speak("Instagram khol rahi hoon.")
                arya_log.push("ARYA", "Instagram khol rahi hoon.")
                subprocess.run(["termux-open-url", "instagram://"])
                input("\n[Instagram khul gaya... Dobara sunne ke liye Enter dabayein] ")
            elif "telegram" in low:
                speak("Telegram khol rahi hoon.")
                arya_log.push("ARYA", "Telegram khol rahi hoon.")
                subprocess.run(["termux-open-url", "tg://"])
                input("\n[Telegram khul gaya... Dobara sunne ke liye Enter dabayein] ")
            elif any(w in low for w in ["maps", "map", "rasta", "navigation"]):
                q = urllib.parse.quote(clean_query(user_text))
                speak("Google Maps khol rahi hoon.")
                arya_log.push("ARYA", "Google Maps khol rahi hoon.")
                subprocess.run(["termux-open-url", f"https://www.google.com/maps/search/{q}"])
                input("\n[Maps khul gaya... Dobara sunne ke liye Enter dabayein] ")
            elif "google" in low or "search" in low:
                q = urllib.parse.quote(clean_query(user_text))
                speak("Google par search kar rahi hoon.")
                arya_log.push("ARYA", "Google par search kar rahi hoon.")
                subprocess.run(["termux-open-url", f"https://www.google.com/search?q={q}"])
                input("\n[Search khul gaya... Dobara sunne ke liye Enter dabayein] ")
            # 20. Background Audio Music
            elif any(w in low for w in ["background", "बैकग्राउंड", "audio"]):
                play_background_music(user_text)
            # 21. YouTube App
            elif any(word in low for word in ["youtube", "यूट्यूब", "u tube", "utube"]):
                open_youtube(user_text)
            # 22. Gemini AI Chat (includes live Q&A & translation)
            else:
                if any(w in low for w in ["backup", "data backup", "code backup", "file backup", "बैकअप"]):
                    send_code_backup_telegram()
                    continue
                ask_gemini(user_text)

            active_until = time.time() + 30
    finally:
        stop_background_music(silent=True)
        subprocess.run(["termux-wake-unlock"])


# --- ARYA CLOUD OVERRIDES ---
def handle_hisab_report():
    try:
        today_total = arya_cloud.get_total("today")
        month_total = arya_cloud.get_total("month")
        speak(f"Aaj ka total kharcha {today_total:.0f} rupaye hai, aur is mahine ka total {month_total:.0f} rupaye hai.")
    except Exception as e:
        speak(f"Report laane mein dikkat aayi: {e}")
        arya_log.push("ARYA", f"Report laane mein dikkat aayi: {e}")

def handle_expense(user_text, low):
    if "delete" in low or any(w in low for w in ["last", "pichla", "aakhri", "hatao"]):
        ok, reply = arya_cloud.delete_last_expense()
        speak(reply)
        arya_log.push("ARYA", reply)
        return
    if "total" in low or "kitna" in low:
        if any(k in low for k in ["month", "mahine", "mahina"]):
            total = arya_cloud.get_total("month")
            speak(f"Is mahine ka total kharcha {total:.0f} rupaye hai.")
            arya_log.push("ARYA", f"Is mahine ka total kharcha {total:.0f} rupaye hai.")
        else:
            total = arya_cloud.get_total("today")
            speak(f"Aaj ka total kharcha {total:.0f} rupaye hai.")
            arya_log.push("ARYA", f"Aaj ka total kharcha {total:.0f} rupaye hai.")
        return
    match = re.search(r"(\d+(?:\.\d+)?)", low)
    if match:
        amount = float(match.group(1))
        item = re.sub(r"\d+(?:\.\d+)?", "", low)
        for w in ["hisab", "kharcha", "expense", "spent", "add karo", "save karo", "rs", "rupees", "rupaye", "ka", "ki", "ke", "हिसाब", "खर्चा", "रुपये"]:
            item = item.replace(w, "")
        item = item.strip().title() or "General Item"
        ok, reply = arya_cloud.add_expense(item, amount)
        speak(reply)
        arya_log.push("ARYA", reply)
    else:
        speak("Amount samajh nahi aaya, dubara boliye.")

def handle_notes(user_text, low):
    note_text = user_text
    for w in ["note save karo", "note likho", "note add karo", "yaad rakhna", "remember", "note", "नोट"]:
        note_text = re.sub(re.escape(w), "", note_text, flags=re.IGNORECASE)
    note_text = note_text.strip()
    if note_text:
        ok, reply = arya_cloud.add_note(note_text)
        speak(reply)
        arya_log.push("ARYA", reply)
    else:
        speak("Kya note save karna hai, woh bhi boliye.")
# --- END ARYA CLOUD OVERRIDES ---

if __name__ == "__main__":
    main()


def sync_memory_supabase(note_text):
    url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_KEY", "")
    if not url or not key:
        return False
    try:
        req = urllib.request.Request(
            f"{url}/rest/v1/arya_memory",
            data=json.dumps({"content": str(note_text), "created_at": str(datetime.datetime.now())}).encode("utf-8"),
            headers={"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json", "Prefer": "return=minimal"},
            method="POST"
        )
        urllib.request.urlopen(req, timeout=8)
        return True
    except Exception:
        return False
