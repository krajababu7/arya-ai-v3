import json, subprocess

def read_notifications(filter_kw=None):
    try:
        raw = subprocess.check_output(
            ["termux-notification-list"],
            text=True, stderr=subprocess.DEVNULL, timeout=10
        ).strip()
        if not raw:
            return "Abhi koi naya notification nahi hai."
        items = json.loads(raw)
    except Exception:
        return "Notifications read nahi ho paye. Android Settings mein Termux:API ko Notification Access dein."

    msgs = []
    for n in items:
        title = (n.get("title") or "").strip()
        content = (n.get("content") or "").strip()
        pkg = (n.get("packageName") or "").lower()
        if not title and not content:
            continue
        if filter_kw and filter_kw.lower() not in pkg and filter_kw.lower() not in title.lower():
            continue
        app = "WhatsApp" if "whatsapp" in pkg else ("SMS" if "mms" in pkg or "messaging" in pkg else "App")
        msgs.append(f"{app} - {title}: {content[:80]}")
        if len(msgs) >= 5:
            break

    if not msgs:
        return "Koi matching notification nahi mila."
    return "Aapke latest notifications hain: " + " | ".join(msgs)
