import os, json, subprocess, importlib

HOME = os.path.expanduser("~")
print("=== ARYA AI PRO v3.0 - SYSTEM HEALTH CHECK ===\n")

# [1] API Keys
print("[1] API Keys:")
keys = [
    "ARYA_TG_TOKEN",
    "GROQ_API_KEY",
    "OPENROUTER_API_KEY",
    "SUPABASE_URL",
    "SUPABASE_KEY",
    "GEMINI_API_KEY",
]
for k in keys:
    val = os.environ.get(k, "")
    status = "SET" if val else "MISSING"
    print(f"  - {k:<20}: {status}")

# [2] Python Modules (v2.0 + v3.0)
print("\n[2] Python Modules:")
modules = [
    "arya_config",
    "arya_ai",
    "arya_features",
    "arya_pro_pack",
    "arya_ultra_pack",
    "arya_mega_pack",
    "arya_master_pack",
    "arya_smart_pack",
    "arya_web",
    "arya_db",
    "arya_voice",
    "arya_agent",
]
for m in modules:
    try:
        importlib.import_module(m)
        print(f"  - {m:<20}: OK")
    except Exception as e:
        print(f"  - {m:<20}: ERROR ({e})")

# [3] Data, DB & Log Files
print("\n[3] Data, DB & Log Files:")
files = [
    "arya_v3.db",
    "arya_memory.json",
    "arya_notes.txt",
    "arya_expenses.txt",
    "arya_error.log",
]
for fname in files:
    fpath = os.path.join(HOME, fname)
    if os.path.exists(fpath):
        size = os.path.getsize(fpath)
        print(f"  - {fname:<20}: OK ({size} bytes)")
    else:
        print(f"  - {fname:<20}: MISSING")

# [4] Termux:API Check
print("\n[4] Termux:API Check:")
try:
    out = subprocess.run(
        ["termux-battery-status"], capture_output=True, text=True, timeout=5
    ).stdout
    d = json.loads(out) if out.strip() else {}
    print(f"  - Battery Status      : OK ({d.get('percentage', '?')}% {d.get('status', '')})")
except Exception as e:
    print(f"  - Battery Status      : ERROR ({e})")

print("\n=== CHECK COMPLETE ===")
