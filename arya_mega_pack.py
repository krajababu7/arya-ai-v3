import os, json, base64, datetime, subprocess, urllib.request, urllib.parse

NOTES_FILE = os.path.expanduser("~/arya_notes.txt")
EXPENSE_FILE = os.path.expanduser("~/arya_expenses.txt")

# 1. AI CAMERA VISION (Gemini Vision)
def analyze_camera_vision(prompt="Is photo mein kya hai? Short Hinglish mein batao."):
    img_path = os.path.expanduser("~/arya_vision.jpg")
    try:
        subprocess.run(["termux-camera-photo", "-c", "0", img_path], timeout=15)
        if not os.path.exists(img_path):
            return "Photo click nahi ho paayi, camera permission check karo."
        api_key = os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            return "GEMINI_API_KEY set nahi hai."
        with open(img_path, "rb") as f:
            b64_img = base64.b64encode(f.read()).decode("utf-8")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
        payload = {
            "contents": [{
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": "image/jpeg", "data": b64_img}}
                ]
            }]
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        res = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())
        text = res["candidates"][0]["content"]["parts"][0]["text"]
        return text.strip()
    except Exception as e:
        return f"Vision error: {e}"

# 2. SMART VOICE NOTES + SUPABASE SYNC
def save_smart_note(note_text):
    clean = note_text.strip()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %I:%M %p")
    line = f"[{ts}] {clean}\n"
    try:
        with open(NOTES_FILE, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass
    # Supabase sync (optional, if table exists)
    url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    key = os.environ.get("SUPABASE_KEY", "")
    if url and key:
        try:
            req = urllib.request.Request(
                f"{url}/rest/v1/arya_notes",
                data=json.dumps({"content": clean, "created_at": str(datetime.datetime.now())}).encode("utf-8"),
                headers={
                    "apikey": key,
                    "Authorization": f"Bearer {key}",
                    "Content-Type": "application/json",
                    "Prefer": "return=minimal"
                },
                method="POST"
            )
            urllib.request.urlopen(req, timeout=6)
        except Exception:
            pass
    return f"Note save kar diya: {clean}"

def read_notes_summary():
    if not os.path.exists(NOTES_FILE):
        return "Abhi koi note saved nahi hai."
    try:
        with open(NOTES_FILE, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f.readlines() if l.strip()]
        if not lines:
            return "Notes file khaali hai."
        last_notes = lines[-5:]
        return "Aapke recent notes: " + " | ".join(last_notes)
    except Exception:
        return "Notes padhne mein dikkat aa rahi hai."

# 3. CLIPBOARD MAGIC (Read / Translate)
def read_or_translate_clipboard(translate=False):
    try:
        clip = subprocess.run(["termux-clipboard-get"], capture_output=True, text=True, timeout=8).stdout.strip()
        if not clip:
            return "Clipboard abhi khaali hai."
        if not translate:
            return f"Clipboard mein likha hai: {clip[:300]}"
        api_key = os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            return f"Clipboard text: {clip[:300]}"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
        prompt = f"Translate or summarize this cleanly in simple Hinglish/Hindi:\n\n{clip[:1000]}"
        req = urllib.request.Request(
            url,
            data=json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        res = json.loads(urllib.request.urlopen(req, timeout=15).read().decode())
        return res["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        return f"Clipboard error: {e}"

# 4. GOOD NIGHT ROUTINE
def good_night_routine():
    try:
        subprocess.run(["termux-torch", "off"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["termux-volume", "music", "2"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass
    exp_summary = "Aaj ka expense record check nahi ho paaya."
    if os.path.exists(EXPENSE_FILE):
        try:
            with open(EXPENSE_FILE, "r", encoding="utf-8") as f:
                data = f.read().strip()
            exp_summary = f"Expense summary: {data[-200:]}" if data else "Aaj koi kharcha record nahi hua."
        except Exception:
            pass
    msg = f"Good Night Rajababu! Torch off aur volume low kar diya hai. {exp_summary}"
    tok = os.environ.get("ARYA_TG_TOKEN", "")
    cid = os.environ.get("ARYA_TG_CHAT_ID", "") or os.environ.get("TELEGRAM_CHAT_ID", "")
    if tok and cid:
        try:
            u = f"https://api.telegram.org/bot{tok}/sendMessage?chat_id={cid}&text={urllib.parse.quote(msg)}"
            urllib.request.urlopen(u, timeout=8)
        except Exception:
            pass
    return msg
