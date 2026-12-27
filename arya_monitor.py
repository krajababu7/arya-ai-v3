import os, json, time, threading, subprocess

class ProactiveMonitor:
    def __init__(self, speak_fn, interval=45):
        self.speak = speak_fn
        self.interval = interval
        self.running = False
        self._last_bat_alert = None
        self._seen_notifs = set()

    def _get_battery(self):
        try:
            raw = subprocess.check_output(
                ["termux-battery-status"],
                text=True, stderr=subprocess.DEVNULL, timeout=8
            ).strip()
            return json.loads(raw)
        except Exception:
            return {}

    def _get_notifications(self):
        try:
            raw = subprocess.check_output(
                ["termux-notification-list"],
                text=True, stderr=subprocess.DEVNULL, timeout=8
            ).strip()
            return json.loads(raw) if raw else []
        except Exception:
            return []

    def _check_battery(self):
        info = self._get_battery()
        pct = info.get("percentage")
        status = (info.get("status") or "").upper()
        if pct is None:
            return
        if pct <= 20 and status != "CHARGING" and self._last_bat_alert != "low":
            self._last_bat_alert = "low"
            msg = f"Rajababu, battery sirf {pct} percent bachi hai. Charger laga lijiye."
            print(f"\n[MONITOR] {msg}")
            self.speak(msg)
        elif pct >= 99 and status == "CHARGING" and self._last_bat_alert != "full":
            self._last_bat_alert = "full"
            msg = "Rajababu, phone ki battery full charge ho gayi hai. Charger nikal sakte hain."
            print(f"\n[MONITOR] {msg}")
            self.speak(msg)
        elif 25 <= pct <= 90:
            self._last_bat_alert = None

    def _check_notifications(self):
        items = self._get_notifications()
        for n in items[:5]:
            nid = str(n.get("id", "")) + "_" + str(n.get("title", ""))
            pkg = (n.get("packageName") or "").lower()
            if nid in self._seen_notifs:
                continue
            self._seen_notifs.add(nid)
            if "whatsapp" in pkg or "mms" in pkg or "messaging" in pkg:
                title = (n.get("title") or "Kisi").strip()
                app = "WhatsApp" if "whatsapp" in pkg else "SMS"
                msg = f"Rajababu, {app} par {title} ka naya message aaya hai."
                print(f"\n[MONITOR] {msg}")
                self.speak(msg)
                break

    def _loop(self):
        # Pehli baar existing notifications ko seen mark karo taaki startup par spam na ho
        for n in self._get_notifications():
            nid = str(n.get("id", "")) + "_" + str(n.get("title", ""))
            self._seen_notifs.add(nid)

        while self.running:
            try:
                self._check_battery()
                self._check_notifications()
            except Exception:
                pass
            time.sleep(self.interval)

    def start(self):
        if not self.running:
            self.running = True
            t = threading.Thread(target=self._loop, daemon=True)
            t.start()
            print("[OK] Proactive Monitor background mein start ho gaya!")

    def stop(self):
        self.running = False

_global_monitor = None

def start_monitor(speak_fn, interval=30):
    global _global_monitor
    if _global_monitor is None:
        _global_monitor = ProactiveMonitor(speak_fn, interval=interval)
        _global_monitor.start()
    return _global_monitor
