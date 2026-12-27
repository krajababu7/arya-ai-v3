import subprocess
import json
import sqlite3
import os
import datetime

# ---------- 1. Termux:API (Android Control) ----------
def get_battery():
    out = subprocess.check_output(["termux-battery-status"]).decode()
    data = json.loads(out)
    return f"बैटरी {data['percentage']}% है और स्टेटस {data['status']} है।"

def toggle_torch(state=True):
    cmd = "on" if state else "off"
    subprocess.run(["termux-torch", cmd])
    return f"टॉर्च {cmd} कर दी गई है।"

def read_notifications():
    out = subprocess.check_output(["termux-notification-list"]).decode()
    notes = json.loads(out)
    if not notes:
        return "कोई नया नोटिफ़िकेशन नहीं है।"
    return "\n".join([f"{n.get('title', 'No Title')}: {n.get('content', '')}" for n in notes[:5]])

def send_sms(number, message):
    subprocess.run(["termux-sms-send", "-n", number, message])
    return "SMS भेज दिया गया है।"

def make_call(number):
    subprocess.run(["termux-telephony-call", number])
    return f"{number} पर कॉल लगा रहा हूँ।"

# ---------- 2. Offline Voice (TTS) ----------
def speak(text):
    subprocess.run(["termux-tts-speak", text])

# ---------- 3. Clipboard & Auto Git Backup ----------
def get_clipboard():
    return subprocess.check_output(["termux-clipboard-get"]).decode().strip()

def set_clipboard(text):
    subprocess.run(["termux-clipboard-set", text])

def auto_git_backup(repo_path=".", msg=None):
    if msg is None:
        msg = f"Auto backup {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}"
    try:
        subprocess.run(["git", "-C", repo_path, "add", "."], check=True)
        subprocess.run(["git", "-C", repo_path, "commit", "-m", msg], check=True)
        subprocess.run(["git", "-C", repo_path, "push"], check=True)
        return "GitHub बैकअप सफल रहा!"
    except subprocess.CalledProcessError as e:
        return f"बैकअप में कोई बदलाव नहीं या एरर: {e}"

# ---------- 4. Camera Vision & Local Memory ----------
def take_photo(filename="vision.jpg", camera_id="0"):
    subprocess.run(["termux-camera-photo", "-c", camera_id, filename])
    return filename

DB_FILE = "arya_memory.db"

def init_memory():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("CREATE TABLE IF NOT EXISTS memory (key TEXT PRIMARY KEY, value TEXT)")
    conn.commit()
    conn.close()

def remember(key, value):
    init_memory()
    conn = sqlite3.connect(DB_FILE)
    conn.execute("REPLACE INTO memory (key, value) VALUES (?, ?)", (key.lower(), value))
    conn.commit()
    conn.close()
    return f"याद रख लिया: {key} = {value}"

def recall(key):
    init_memory()
    conn = sqlite3.connect(DB_FILE)
    cur = conn.execute("SELECT value FROM memory WHERE key = ?", (key.lower(),))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else "यह मुझे याद नहीं है।"
