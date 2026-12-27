import json, subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer
import arya_ultra_pack as ultra

HTML = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARYA AI PRO</title>
<style>
  body { background:#0b0f19; color:#e2e8f0; font-family:sans-serif; text-align:center; padding:20px; }
  h2 { color:#38bdf8; letter-spacing:2px; }
  .card { background:#111827; border:1px solid #1e293b; border-radius:12px; padding:15px; margin:12px auto; max-width:360px; }
  button { width:45%; margin:6px 2%; padding:14px; border:none; border-radius:10px; font-weight:bold; font-size:15px; cursor:pointer; color:#0b0f19; }
  .cyan { background:#38bdf8; } .green { background:#4ade80; } .yellow { background:#facc15; } .pink { background:#f472b6; }
  #out { color:#a5f3fc; margin-top:12px; font-size:14px; }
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
  </div>
  <div id="out">Ready...</div>
<script>
function run(cmd){
  fetch('/cmd?c=' + cmd).then(r => r.text()).then(t => document.getElementById('out').innerText = t);
}
</script>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/cmd?c="):
            c = self.path.split("/cmd?c=")[1].strip()
            msg = "Done"
            if c == "freefire": msg = ultra.smart_open_app("free fire")
            elif c == "whatsapp": msg = ultra.smart_open_app("whatsapp")
            elif c == "youtube": msg = ultra.smart_open_app("youtube")
            elif c == "torch_on":
                subprocess.run(["termux-torch", "on"])
                msg = "Torch ON"
            elif c == "torch_off":
                subprocess.run(["termux-torch", "off"])
                msg = "Torch OFF"
            elif c == "battery":
                out = subprocess.run(["termux-battery-status"], capture_output=True, text=True).stdout
                d = json.loads(out) if out.strip() else {}
                msg = f"Battery: {d.get('percentage', '?')}% ({d.get('status', '')})"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(msg.encode())
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML.encode())
    def log_message(self, format, *args): pass

if __name__ == "__main__":
    print("Arya Web Dashboard running at http://127.0.0.1:5000")
    HTTPServer(("127.0.0.1", 5000), Handler).serve_forever()
