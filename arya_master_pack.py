import arya_ai
import os, json, zipfile, datetime, subprocess, urllib.request
import arya_ultra_pack as ultra

# 1. SMART VOICE-SHORTCUT ALIASES (Mishearing Fix)
VOICE_ALIASES = {
    "free open": "free fire",
    "ff open": "free fire",
    "fire kholo": "free fire",
    "game kholo": "free fire",
    "whats app": "whatsapp",
    "message app": "whatsapp",
    "insta": "instagram",
    "reels": "instagram",
}

def resolve_alias(text):
    t = text.lower().strip()
    for alias, real in VOICE_ALIASES.items():
        if alias in t:
            return ultra.smart_open_app(real)
    return None

# 2. AUTO ZIP BACKUP TO TELEGRAM
def create_and_send_zip_backup():
    home = os.path.expanduser("~")
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    zip_path = os.path.join(home, f"arya_backup_{ts}.zip")
    files = [
        "assistant.py", "arya_features.py", "arya_pro_pack.py",
        "arya_ultra_pack.py", "arya_mega_pack.py", "arya_master_pack.py",
        "arya_web.py", "arya_check.py", "watchdog_arya.sh",
        "arya_notes.txt", "arya_expenses.txt"
    ]
    try:
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for fname in files:
                fpath = os.path.join(home, fname)
                if os.path.exists(fpath):
                    zf.write(fpath, arcname=fname)
    except Exception as e:
        return f"Backup zip banane mein error: {e}"

    tok = os.environ.get("ARYA_TG_TOKEN", "")
    cid = os.environ.get("ARYA_TG_CHAT_ID", "") or os.environ.get("TELEGRAM_CHAT_ID", "")
    if tok and cid:
        try:
            subprocess.run([
                "curl", "-s", "-X", "POST",
                f"https://api.telegram.org/bot{tok}/sendDocument",
                "-F", f"chat_id={cid}",
                "-F", f"document=@{zip_path}",
                "-F", f"caption=Arya Auto Backup ({ts})"
            ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=30)
            return f"Backup zip ban kar Telegram par send ho gaya: arya_backup_{ts}.zip"
        except Exception:
            pass
    return f"Backup zip locally save ho gaya: {zip_path}"

# 3. INTERACTIVE QUIZ / STORY MODE (Gemini)
def _ask_gemini_quick(prompt):
    return arya_ai.ask_ai(prompt)

def tell_scifi_story():
    try:
        return _ask_gemini_quick(
            "Ek chhoti, interesting 4-5 line ki Hindi/Hinglish sci-fi kahani sunao (binary, AI ya space theme par)."
        )
    except Exception as e:
        return f"Story error: {e}"

def ask_tech_quiz():
    try:
        return _ask_gemini_quick(
            "Python ya Tech se related 1 interesting multiple-choice quiz sawal Hinglish mein poocho (short, bina answer bataye)."
        )
    except Exception as e:
        return f"Quiz error: {e}"
