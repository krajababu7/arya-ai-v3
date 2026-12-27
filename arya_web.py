import arya_agent
import arya_ai
import os, json, subprocess, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import arya_ultra_pack as ultra
import arya_mega_pack as mega
import arya_master_pack as master
import arya_config as cfg

HTML = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARYA AI PRO v2.0</title>
<style>
  body { background:#0b0f19; color:#e2e8f0; font-family:sans-serif; text-align:center; padding:16px; }
  h2 { color:#38bdf8; letter-spacing:2px; margin-bottom:8px; }
  .card { background:#111827; border:1px solid #1e293b; border-radius:12px; padding:14px; margin:12px auto; max-width:380px; }
  button { width:45%; margin:5px 2%; padding:12px; border:none; border-radius:10px; font-weight:bold; font-size:14px; cursor:pointer; color:#0b0f19; }
  .cyan { background:#38bdf8; } .green { background:#4ade80; } .yellow { background:#facc15; } .pink { background:#f472b6; }
  input { width:65%; padding:10px; border-radius:8px; border:1px solid #334155; background:#0f172a; color:#fff; }
  #out { color:#a5f3fc; margin-top:12px; font-size:14px; white-space:pre-wrap; text-align:left; background:#0f172a; padding:10px; border-radius:8px; min-height:40px; }
</style>
</head>
<body>
  <h2>✦ ARYA PRO v2.0 ✦</h2>
  <div class="card">
    <button class="green" onclick="run('freefire')">🎮 Free Fire</button>
    <button class="cyan" onclick="run('whatsapp')">💬 WhatsApp</button>
    <button class="yellow" onclick="run('torch_on')">🔦 Torch ON</button>
    <button class="pink" onclick="run('torch_off')">🌑 Torch OFF</button>
    <button class="cyan" onclick="run('battery')">🔋 Battery</button>
    <button class="green" onclick="run('youtube')">▶ YouTube</button>
    <button class="yellow" onclick="run('vision')">📷 AI Vision</button>
    <button class="pink" onclick="run('backup')">📦 ZIP Backup</button>
    <button class="cyan" onclick="run('quiz')">🧠 Quiz</button>
    <button class="green" onclick="run('story')">📖 Story</button>
  </div>
  <div class="card">
    <input id="note" placeholder="Naya note likho...">
    <button class="cyan" style="width:28%;" onclick="addNote()">Save</button>
    <button class="yellow" style="width:94%; margin-top:8px;" onclick="run('notes')">📝 Recent Notes Dekho</button>
  </div>
  <div class="card">
    <input id="chat" placeholder="Arya se type karke poocho...">
    <button class="green" style="width:28%;" onclick="askChat()">Send</button>
  </div>
  <div class="card">
    <div id="out">Ready...</div>
  </div>
<script>
function run(cmd){
  document.getElementById('out').innerText = 'Running ' + cmd + '...';
  fetch('/cmd?c=' + encodeURIComponent(cmd)).then(r => r.text()).then(t => document.getElementById('out').innerText = t);
}
function askChat(){
  const q = document.getElementById('chat').value.trim();
  if(!q) return;
  document.getElementById('out').innerText = 'Soch rahi hoon...';
  fetch('/chat?q=' + encodeURIComponent(q)).then(r => r.text()).then(t => {
    document.getElementById('out').innerText = t;
    document.getElementById('chat').value = '';
  });
}
function addNote(){
  const n = document.getElementById('note').value.trim();
  if(!n) return;
  fetch('/note?t=' + encodeURIComponent(n)).then(r => r.text()).then(t => {
    document.getElementById('out').innerText = t;
    document.getElementById('note').value = '';
  });
}
</script>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)
        msg = "Done"
        if parsed.path == "/cmd":
            c = qs.get("c", [""])[0]
            try:
                if c == "freefire": msg = ultra.smart_open_app("free fire")
                elif c == "whatsapp": msg = ultra.smart_open_app("whatsapp")
                elif c == "youtube": msg = ultra.smart_open_app("youtube")
                elif c == "torch_on":
                    subprocess.run(["termux-torch", "on"], timeout=5)
                    msg = "Torch ON"
                elif c == "torch_off":
                    subprocess.run(["termux-torch", "off"], timeout=5)
                    msg = "Torch OFF"
                elif c == "battery":
                    out = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=8).stdout
                    d = json.loads(out) if out.strip() else {}
                    msg = f"Battery: {d.get('percentage', '?')}% ({d.get('status', '')})"
                elif c == "vision": msg = mega.analyze_camera_vision()
                elif c == "backup": msg = master.create_and_send_zip_backup()
                elif c == "quiz": msg = master.ask_tech_quiz()
                elif c == "story": msg = master.tell_scifi_story()
                elif c == "notes": msg = mega.read_notes_summary()
            except Exception as e:
                cfg.log_error("arya_web", e)
                msg = f"Error: {e}"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(msg.encode("utf-8"))
        elif parsed.path == "/chat":
            q = qs.get("q", [""])[0]
            msg = arya_agent.run_agent(q) if q else "Kuch likho."
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(msg.encode("utf-8"))
        elif parsed.path == "/note":
            txt = qs.get("t", [""])[0]
            msg = mega.save_smart_note(txt) if txt else "Empty note"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(msg.encode("utf-8"))
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML.encode("utf-8"))
    def log_message(self, format, *args): pass

if __name__ == "__main__":
    print("Arya Web Dashboard running at http://127.0.0.1:5000")
    HTTPServer(("127.0.0.1", 5000), Handler).serve_forever()
