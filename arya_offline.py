import os, json, subprocess, datetime

def _run(cmd, timeout=5):
    try:
        return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=timeout).strip()
    except Exception:
        return ""

def offline_reply(text):
    q = str(text).lower()
    if any(k in q for k in ["time", "samay", "baje", "kitna baja"]):
        return f"Abhi samay hai {datetime.datetime.now().strftime('%I:%M %p')}."
    if any(k in q for k in ["date", "tarikh", "aaj kya din"]):
        return f"Aaj {datetime.datetime.now().strftime('%A, %d %B %Y')} hai."
    if "battery" in q or "charge" in q:
        raw = _run(["termux-battery-status"])
        if raw:
            try:
                b = json.loads(raw)
                return f"Battery {b.get('percentage', '?')}% hai ({b.get('status', 'UNKNOWN')})."
            except Exception:
                pass
        return "Battery status read nahi ho paya."
    if "torch on" in q or "flashlight on" in q or "light on" in q:
        _run(["termux-torch", "on"])
        return "Torch on kar diya hai."
    if "torch off" in q or "flashlight off" in q or "light off" in q:
        _run(["termux-torch", "off"])
        return "Torch off kar diya hai."
    if "wifi" in q or "wi-fi" in q or "network" in q:
        raw = _run(["termux-wifi-connectioninfo"])
        if raw:
            try:
                w = json.loads(raw)
                return f"Wi-Fi: {w.get('ssid', 'Not connected')} (IP: {w.get('ip', 'N/A')})."
            except Exception:
                pass
        return "Wi-Fi info available nahi hai."
    if "files" in q or "folder" in q:
        try:
            count = len(os.listdir(os.path.expanduser("~")))
            return f"Home folder mein {count} files/folders hain."
        except Exception:
            return "Folder read nahi ho paya."
    return None
