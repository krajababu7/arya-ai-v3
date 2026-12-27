import json, subprocess, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import arya_music, arya_actions, arya_vision, arya_notify

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ARYA v5.0 Control HUD</title>
<style>
  body { background:#0b0f19; color:#e2e8f0; font-family:system-ui,sans-serif; margin:0; padding:16px; }
  h1 { color:#38bdf8; margin:0 0 6px; font-size:22px; }
  .sub { color:#94a3b8; font-size:13px; margin-bottom:16px; }
  .grid { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:14px; }
  button { background:#1e293b; color:#f8fafc; border:1px solid #334155; border-radius:10px; padding:12px; font-size:14px; cursor:pointer; }
  button:active { background:#0ea5e9; color:#000; }
  .box { display:flex; gap:8px; margin-bottom:12px; }
  input { flex:1; background:#111827; color:#fff; border:1px solid #334155; border-radius:10px; padding:11px; font-size:14px; }
  #out { background:#111827; border:1px solid #1e293b; border-radius:10px; padding:12px; min-height:70px; font-size:14px; white-space:pre-wrap; color:#7dd3fc; }
</style>
</head>
<body>
  <h1>ARYA v5.0 HUD</h1>
  <div class="sub">Termux Mobile &amp; Remote Control Panel</div>

  <div class="box">
    <input id="song" placeholder="Song ya singer ka naam...">
    <button onclick="act('play', document.getElementById('song').value)">Play RVX</button>
  </div>

  <div class="grid">
    <button onclick="act('next', '')">Next Song</button>
    <button onclick="act('cmd', 'battery kitni hai')">Battery Status</button>
    <button onclick="act('cmd', 'torch on')">Torch ON</button>
    <button onclick="act('cmd', 'torch off')">Torch OFF</button>
    <button onclick="act('cmd', 'volume full')">Volume Full</button>
    <button onclick="act('cmd', 'volume kam')">Volume Low</button>
    <button onclick="act('notify', '')">Notifications</button>
    <button onclick="act('vision', '')">Camera AI</button>
    <button onclick="act('cmd', 'good morning')">Morning Briefing</button>
    <button onclick="act('cmd', 'reminder batao')">Reminders</button>
  </div>

  <div class="box">
    <input id="cmd" placeholder="Koi bhi command likho...">
    <button onclick="act('cmd', document.getElementById('cmd').value)">Send</button>
  </div>

  <div id="out">Ready. Koi button dabao ya command bhejo...</div>

<script>
async function act(type, val) {
  const out = document.getElementById('out');
  out.textContent = 'Working...';
  try {
    const r = await fetch(`/api?type=${encodeURIComponent(type)}&val=${encodeURIComponent(val)}`);
    const d = await r.json();
    out.textContent = d.reply || 'Done';
  } catch (e) {
    out.textContent = 'Error: ' + e;
  }
}
</script>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML.encode("utf-8"))
            return

        if parsed.path == "/api":
            qs = urllib.parse.parse_qs(parsed.query)
            typ = (qs.get("type") or [""])[0]
            val = (qs.get("val") or [""])[0]
            reply = "Command samajh nahi aaya."

            if typ == "play":
                reply = arya_music.play_youtube_song(val or "hindi song")
            elif typ == "next":
                reply = arya_music.play_youtube_song("next song")
            elif typ == "notify":
                reply = arya_notify.read_notifications()
            elif typ == "vision":
                reply = arya_vision.analyze_camera()
            elif typ == "cmd":
                reply = arya_actions.handle_all(val) or f"Received: {val}"

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps({"reply": reply}).encode("utf-8"))
            return

        self.send_response(404)
        self.end_headers()

if __name__ == "__main__":
    port = 5050
    print(f"[OK] ARYA HUD running at http://localhost:{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

import threading

_hud_started = False

def start_hud(port=5000):
    global _hud_started
    if _hud_started:
        return
    _hud_started = True
    def _run():
        try:
            print(f"[OK] ARYA HUD running at http://localhost:{port}")
            HTTPServer(("0.0.0.0", port), Handler).serve_forever()
        except Exception as e:
            print(f"[HUD WARN] {e}")
    threading.Thread(target=_run, daemon=True).start()
