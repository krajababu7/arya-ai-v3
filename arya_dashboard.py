import http.server
import urllib.parse
import arya_extras as ax

PORT = 5000

HTML = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Arya Dashboard</title>
<style>
  body { font-family: sans-serif; background: #111; color: #eee; padding: 16px; text-align: center; }
  h2 { color: #00e5ff; }
  .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; max-width: 420px; margin: 16px auto; }
  button, a.btn { background: #1f2937; color: #fff; border: 1px solid #00e5ff; padding: 14px; border-radius: 10px; text-decoration: none; font-size: 14px; display: block; }
  button:active, a.btn:active { background: #00e5ff; color: #000; }
  input { width: 70%; padding: 10px; border-radius: 8px; border: none; }
  .out { background: #1e1e1e; border-radius: 10px; padding: 12px; margin: 16px auto; max-width: 420px; min-height: 40px; text-align: left; }
</style>
</head>
<body>
  <h2>Arya Offline Control</h2>
  <form method="GET" action="/">
    <input type="text" name="cmd" placeholder="Command likho (e.g. phone status)" required>
    <button type="submit" style="display:inline; padding:10px 14px;">Run</button>
  </form>
  <div class="out"><b>Result:</b> {RESULT}</div>
  <div class="grid">
    <a class="btn" href="/?cmd=phone+ka+status">Phone Status</a>
    <a class="btn" href="/?cmd=good+morning+arya">Morning Briefing</a>
    <a class="btn" href="/?cmd=study+mode">Study Mode</a>
    <a class="btn" href="/?cmd=night+mode">Night Mode</a>
    <a class="btn" href="/?cmd=wifi+status">Wi-Fi Info</a>
    <a class="btn" href="/?cmd=notes+dikhao">Show Notes</a>
    <a class="btn" href="/?cmd=battery+alert+on">Battery Guard ON</a>
    <a class="btn" href="/?cmd=cache+clean">Clean Temp</a>
  </div>
</body>
</html>"""

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        cmd = params.get("cmd", [""])[0]
        result = ax.handle_extra_command(cmd) if cmd else "Koi button dabao ya command likho."
        if result is None:
            result = "Command recognize nahi hua."
        page = HTML.replace("{RESULT}", str(result))
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))
    def log_message(self, format, *args):
        pass

print(f"Arya Dashboard ready! Browser mein kholo: http://127.0.0.1:{PORT}")
http.server.HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
