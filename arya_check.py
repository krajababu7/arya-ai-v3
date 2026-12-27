import os, json, subprocess, importlib

print("=== ARYA AI PRO - SYSTEM HEALTH CHECK ===\n")

# 1. Check API Keys
keys = [
    "ARYA_TG_TOKEN", "GROQ_API_KEY", "OPENROUTER_API_KEY",
    "SUPABASE_URL", "SUPABASE_KEY", "GEMINI_API_KEY"
]
print("[1] API Keys:")
for k in keys:
    status = "SET" if os.environ.get(k) else "EMPTY"
    print(f"  - {k:<20}: {status}")

# 2. Check Modules
mods = ["arya_features", "arya_pro_pack", "arya_ultra_pack", "arya_mega_pack", "arya_web"]
print("\n[2] Python Modules:")
for m in mods:
    try:
        importlib.import_module(m)
        print(f"  - {m:<20}: OK")
    except Exception as e:
        print(f"  - {m:<20}: ERROR ({e})")

# 3. Check Termux Battery API
print("\n[3] Termux:API Check:")
try:
    out = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=8).stdout
    pct = json.loads(out).get("percentage", "?")
    print(f"  - Battery Status      : OK ({pct}%)")
except Exception as e:
    print(f"  - Battery Status      : ERROR ({e})")

print("\n=== CHECK COMPLETE ===")
