import arya_coder
import arya_log
import json, subprocess, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
import arya_music, arya_actions, arya_vision, arya_notify

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no">
<title>ARYA ORBIT_SYS_01 // Monitor Mode</title>
<style>
  :root {
    --bg: #03060c;
    --cyan: #00f0ff;
    --mag: #e03cff;
    --dim: rgba(0, 240, 255, 0.22);
    --text: #a5f3fc;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'Courier New', monospace;
    min-height: 100vh;
    overflow-x: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 10px 12px 14px;
    background-image:
      linear-gradient(rgba(0,240,255,0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(0,240,255,0.03) 1px, transparent 1px);
    background-size: 24px 24px;
  }
  .top-bar {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    font-size: 10px;
    letter-spacing: 1px;
    border-top: 1px solid var(--dim);
    padding-top: 6px;
  }
  .sys-tag { color: var(--cyan); font-weight: bold; font-size: 12px; text-shadow: 0 0 8px var(--cyan); }
  .sys-sub { color: #67e8f9; opacity: 0.75; margin-top: 3px; }
  .radar-wrap { position: relative; width: 132px; height: 132px; margin: -6px auto 0; }
  .status-pill {
    text-align: right;
    color: var(--mag);
    text-shadow: 0 0 6px var(--mag);
  }
  .globe-wrap {
    position: relative;
    width: 100%;
    max-width: 340px;
    aspect-ratio: 1 / 1;
    margin: 4px auto;
  }
  canvas { display: block; width: 100%; height: 100%; }
  .bottom-panels {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .panel {
    border: 1px solid var(--dim);
    background: rgba(5, 12, 24, 0.75);
    border-radius: 4px;
    padding: 6px 8px;
    position: relative;
  }
  .panel-title {
    font-size: 9px;
    color: var(--cyan);
    letter-spacing: 1.5px;
    margin-bottom: 4px;
    display: flex;
    justify-content: space-between;
  }
  .wave-box { height: 58px; }
  .spec-row { display: grid; grid-template-columns: 1fr 86px; gap: 8px; align-items: stretch; }
  .spec-box { height: 74px; }
  .donut-col {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    padding: 4px 0;
  }
  .donut {
    width: 66px; height: 32px;
    display: flex; align-items: center; justify-content: space-between;
    font-size: 10px;
    color: var(--cyan);
  }
  .ring {
    width: 28px; height: 28px; border-radius: 50%;
    border: 3px solid rgba(0,240,255,0.2);
    border-top-color: var(--mag);
    border-right-color: var(--cyan);
    display: flex; align-items: center; justify-content: center;
    font-size: 8px; color: #fff;
  }
  .controls {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 6px;
    margin-top: 2px;
  }
  button {
    background: rgba(0, 240, 255, 0.08);
    color: var(--cyan);
    border: 1px solid rgba(0, 240, 255, 0.45);
    border-radius: 4px;
    padding: 8px 4px;
    font-size: 10px;
    font-family: inherit;
    letter-spacing: 0.5px;
    cursor: pointer;
    text-transform: uppercase;
  }
  button:active { background: var(--mag); color: #000; border-color: var(--mag); }
  #log {
    font-size: 10px;
    color: #e879f9;
    text-align: center;
    min-height: 14px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
</style>
</head>
<body>

  <div>
    <div class="top-bar">
      <div>
        <div class="sys-tag">ORBIT_SYS_01</div>
        <div class="sys-sub" id="clock">SYNCING...</div>
        <div class="sys-sub">ARYA v5.0 // TERMUX</div>
      </div>
      <div class="radar-wrap"><canvas id="radar"></canvas></div>
      <div class="status-pill">
        <div id="batText">BAT: --%</div>
        <div id="statText">ONLINE</div>
      </div>
    </div>

    <div class="globe-wrap">
      <canvas id="globe"></canvas>
    </div>
  </div>

  <div class="bottom-panels">
    <div class="panel">
      <div class="panel-title"><span>SPEC_SIG_ANALYZER</span><span>LIVE</span></div>
      <div class="wave-box"><canvas id="wave"></canvas></div>
    </div>

    <div class="spec-row">
      <div class="panel">
        <div class="panel-title"><span>SPEC_FRE_ANALYZER</span><span>ACTIVE</span></div>
        <div class="spec-box"><canvas id="spec"></canvas></div>
      </div>
      <div class="panel donut-col">
        <div class="donut"><div class="ring" id="batRing">--</div><span>BAT</span></div>
        <div class="donut"><div class="ring" id="sigRing">98</div><span>SIG</span></div>
      </div>
    </div>

    <div id="log">READY // TAP ANY HUD CONTROL</div>

    <div class="controls">
      <button onclick="act('next')">NEXT</button>
      <button onclick="act('torch_on')">TORCH</button>
      <button onclick="act('notify')">NOTIF</button>
      <button onclick="act('vision')">VISION</button>
    </div>
  </div>

<script>
let batPct = 82;
async function refreshStatus() {
  try {
    const r = await fetch('/api?type=status');
    const d = await r.json();
    if (d.battery !== null && d.battery !== undefined) {
      batPct = d.battery;
      document.getElementById('batText').textContent = `BAT: ${batPct}%`;
      document.getElementById('batRing').textContent = `${batPct}`;
    }
    document.getElementById('statText').textContent = d.charging ? 'CHARGING' : 'ONLINE';
  } catch (e) {}
}
setInterval(() => {
  const now = new Date();
  document.getElementById('clock').textContent = now.toLocaleTimeString();
}, 1000);
refreshStatus();
setInterval(refreshStatus, 15000);

async function act(type) {
  const log = document.getElementById('log');
  log.textContent = 'EXECUTING: ' + type.toUpperCase() + '...';
  try {
    const r = await fetch('/api?type=' + encodeURIComponent(type));
    const d = await r.json();
    log.textContent = d.reply || 'DONE';
  } catch (e) {
    log.textContent = 'ERR: ' + e;
  }
}

function fit(c) {
  const dpr = window.devicePixelRatio || 1;
  const r = c.getBoundingClientRect();
  c.width = Math.max(1, r.width * dpr);
  c.height = Math.max(1, r.height * dpr);
  const ctx = c.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w: r.width, h: r.height };
}

let t = 0;
function draw() {
  t += 0.03;

  // 1. TOP RADAR
  {
    const c = document.getElementById('radar');
    const { ctx, w, h } = fit(c);
    const cx = w/2, cy = h/2, R = Math.min(w,h)/2 - 6;
    ctx.clearRect(0,0,w,h);
    [R, R*0.76, R*0.52].forEach((rr, i) => {
      ctx.beginPath();
      ctx.arc(cx, cy, rr, 0, Math.PI*2);
      ctx.strokeStyle = i === 1 ? 'rgba(224,60,255,0.65)' : 'rgba(0,240,255,0.35)';
      ctx.lineWidth = i === 1 ? 2 : 1;
      ctx.stroke();
    });
    // Rotating arc segments
    for (let i = 0; i < 3; i++) {
      const a = t * (i % 2 ? -0.9 : 1.1) + i * 2.1;
      ctx.beginPath();
      ctx.arc(cx, cy, R*0.64, a, a + 1.0);
      ctx.strokeStyle = i === 0 ? '#e03cff' : '#00f0ff';
      ctx.lineWidth = 4;
      ctx.stroke();
    }
    // Sweep line
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + Math.cos(t*1.6)*R, cy + Math.sin(t*1.6)*R);
    ctx.strokeStyle = 'rgba(0,240,255,0.8)';
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }

  // 2. CENTER GLOBE + DEGREE RINGS + RADIAL EQUALIZER
  {
    const c = document.getElementById('globe');
    const { ctx, w, h } = fit(c);
    const cx = w/2, cy = h/2, R = Math.min(w,h)*0.27;
    ctx.clearRect(0,0,w,h);

    // Outer cyan dashed ring
    ctx.beginPath();
    ctx.arc(cx, cy, R*1.68, 0, Math.PI*2);
    ctx.strokeStyle = 'rgba(0,240,255,0.35)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Degree tick ring
    const ticks = 72;
    for (let i = 0; i < ticks; i++) {
      const a = (i / ticks) * Math.PI * 2 + t * 0.08;
      const inner = R * 1.24;
      const pulse = Math.sin(t * 3 + i * 0.45) * 0.5 + 0.5;
      const isMag = (i % 9 === 0 || (i > 12 && i < 24) || (i > 48 && i < 60));
      const len = R * (0.08 + pulse * 0.22);
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a)*inner, cy + Math.sin(a)*inner);
      ctx.lineTo(cx + Math.cos(a)*(inner + len), cy + Math.sin(a)*(inner + len));
      ctx.strokeStyle = isMag ? '#e03cff' : '#00f0ff';
      ctx.lineWidth = 2.2;
      ctx.stroke();
    }

    // Inner glowing ring
    ctx.beginPath();
    ctx.arc(cx, cy, R*1.16, 0, Math.PI*2);
    ctx.strokeStyle = 'rgba(0,240,255,0.75)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // Earth Sphere glow
    const grad = ctx.createRadialGradient(cx - R*0.3, cy - R*0.3, R*0.1, cx, cy, R);
    grad.addColorStop(0, '#38bdf8');
    grad.addColorStop(0.45, '#0c4a6e');
    grad.addColorStop(0.85, '#061529');
    grad.addColorStop(1, '#020617');
    ctx.beginPath();
    ctx.arc(cx, cy, R, 0, Math.PI*2);
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.strokeStyle = 'rgba(0,240,255,0.9)';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Clip latitude/longitude grid + glowing continent nodes
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, R - 1, 0, Math.PI*2);
    ctx.clip();
    ctx.strokeStyle = 'rgba(0,240,255,0.28)';
    ctx.lineWidth = 1;
    for (let lat = -2; lat <= 2; lat++) {
      ctx.beginPath();
      ctx.ellipse(cx, cy + lat*R*0.32, R, R*0.18, 0, 0, Math.PI*2);
      ctx.stroke();
    }
    for (let lon = 0; lon < 6; lon++) {
      const rx = Math.abs(Math.cos(t*0.25 + lon*0.52)) * R;
      ctx.beginPath();
      ctx.ellipse(cx, cy, Math.max(2, rx), R, 0, 0, Math.PI*2);
      ctx.stroke();
    }
    // Glowing city lights
    for (let i = 0; i < 24; i++) {
      const ang = t*0.35 + i * 0.7;
      const x = cx + Math.sin(ang) * R * (0.2 + (i%5)*0.14);
      const y = cy + Math.cos(i*1.9) * R * 0.65;
      ctx.fillStyle = i % 3 === 0 ? '#e03cff' : '#7dd3fc';
      ctx.fillRect(x, y, 2.5, 2.5);
    }
    ctx.restore();
  }

  // 3. WAVEFORM EQUALIZER
  {
    const c = document.getElementById('wave');
    const { ctx, w, h } = fit(c);
    ctx.clearRect(0,0,w,h);
    const bars = 46;
    const gap = w / bars;
    for (let i = 0; i < bars; i++) {
      const env = Math.sin((i / bars) * Math.PI);
      const amp = (Math.abs(Math.sin(t * 2.6 + i * 0.35)) * 0.75 + 0.15) * env;
      const bh = amp * h * 0.92;
      const x = i * gap + 1;
      const grad = ctx.createLinearGradient(x, (h-bh)/2, x, (h+bh)/2);
      grad.addColorStop(0, '#00f0ff');
      grad.addColorStop(0.5, '#e03cff');
      grad.addColorStop(1, '#00f0ff');
      ctx.fillStyle = grad;
      ctx.fillRect(x, (h - bh)/2, Math.max(2, gap - 2), bh);
    }
  }

  // 4. SPECTRUM GRAPH
  {
    const c = document.getElementById('spec');
    const { ctx, w, h } = fit(c);
    ctx.clearRect(0,0,w,h);
    const pts = 28;
    const step = w / (pts - 1);
    ctx.beginPath();
    ctx.moveTo(0, h);
    for (let i = 0; i < pts; i++) {
      const val = (Math.sin(t*2 + i*0.5)*0.35 + Math.cos(t*1.3 + i*0.25)*0.25 + 0.45);
      const y = h - Math.max(6, Math.min(h - 6, val * h * 0.85));
      ctx.lineTo(i * step, y);
    }
    ctx.lineTo(w, h);
    ctx.closePath();
    const g = ctx.createLinearGradient(0, 0, w, 0);
    g.addColorStop(0, 'rgba(0,240,255,0.45)');
    g.addColorStop(0.55, 'rgba(224,60,255,0.5)');
    g.addColorStop(1, 'rgba(0,240,255,0.35)');
    ctx.fillStyle = g;
    ctx.fill();
    ctx.strokeStyle = '#00f0ff';
    ctx.lineWidth = 1.5;
    ctx.stroke();
  }

  requestAnimationFrame(draw);
}
draw();

setInterval(async () => {
  try {
    const r = await fetch("/api?type=logs");
    const d = await r.json();
    if (d.logs && d.logs.length) {
      const last = d.logs[d.logs.length - 1];
      document.getElementById("log").textContent = `[${last.ts}] ${last.role}: ${last.text}`;
    }
  } catch (e) {}
}, 2500);

async function runCode() {
  const inp = document.getElementById("codeTask");
  const task = (inp.value || "").trim();
  if (!task) return;
  document.getElementById("log").textContent = "[AUTO-CODER] Running: " + task;
  try {
    const r = await fetch("/api?type=code&task=" + encodeURIComponent(task));
    const d = await r.json();
    document.getElementById("log").textContent = d.reply || "Done.";
  } catch (e) {
    document.getElementById("log").textContent = "HUD Error: " + e;
  }
}

</script>

<div style="position:fixed;bottom:52px;left:12px;right:12px;display:flex;gap:8px;z-index:999;">
  <input id="codeTask" placeholder="Auto-Coder task likho..." style="flex:1;padding:8px 10px;background:#07131a;color:#00f0ff;border:1px solid #00f0ff;border-radius:6px;font-family:monospace;">
  <button onclick="runCode()" style="padding:8px 14px;background:#00f0ff;color:#001018;font-weight:bold;border:none;border-radius:6px;cursor:pointer;">RUN CODE</button>
</div>
</body>
</html>"""

def _get_battery_info():
    try:
        raw = subprocess.check_output(
            ["termux-battery-status"],
            text=True, stderr=subprocess.DEVNULL, timeout=5
        ).strip()
        d = json.loads(raw)
        return {
            "battery": d.get("percentage"),
            "charging": (d.get("status") or "").upper() == "CHARGING"
        }
    except Exception:
        return {"battery": None, "charging": False}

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
            if typ == "status":
                data = _get_battery_info()
            elif typ == "next":
                data = {"reply": arya_music.play_youtube_song("next song")}
            elif typ == "torch_on":
                data = {"reply": arya_actions.handle_all("torch on") or "Torch toggled"}
            elif typ == "notify":
                data = {"reply": arya_notify.read_notifications()}
            elif typ == "vision":
                data = {"reply": arya_vision.analyze_camera()}
            elif typ == "logs":
                data = {"logs": arya_log.get_recent()}
            elif typ == "code":
                task = qs.get("task", [""])[0].strip()
                data = {"reply": arya_coder.auto_code(task) if task else "Task empty hai."}
            else:
                data = {"reply": "OK"}

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(json.dumps(data).encode("utf-8"))
            return

        self.send_response(404)
        self.end_headers()

if __name__ == "__main__":
    port = 5055
    print(f"[OK] ARYA ORBIT_SYS_01 Monitor HUD: http://localhost:{port}")
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()
