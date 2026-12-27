import os

HOME = os.path.expanduser("~")
NOTES_FILE = os.path.join(HOME, "arya_notes.txt")
EXPENSE_FILE = os.path.join(HOME, "arya_expenses.txt")
ERROR_LOG = os.path.join(HOME, "arya_error.log")

# API Keys & IDs (Environment se)
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
TELEGRAM_BOT_TOKEN = os.environ.get("ARYA_TG_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("ARYA_TG_CHAT_ID", "") or os.environ.get("TELEGRAM_CHAT_ID", "")
SUPABASE_URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")

# App Targets (Deep Link + am start)
APP_PACKAGES = {
    "free fire": "com.dts.freefiremax",
    "whatsapp": "com.whatsapp",
    "instagram": "com.instagram.android",
    "youtube": "com.google.android.youtube",
    "telegram": "org.telegram.messenger",
    "chrome": "com.android.chrome",
}

def log_error(context, err):
    import datetime
    try:
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {context}: {err}\n")
    except Exception:
        pass
