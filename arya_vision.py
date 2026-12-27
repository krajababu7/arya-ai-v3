import os, json, base64, subprocess, urllib.request

PHOTO_PATH = os.path.expanduser("~/.arya_vision.jpg")

def analyze_camera(prompt="Is photo mein kya hai? Short aur clear Hinglish mein batao."):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "GEMINI_API_KEY set nahi hai. ~/.bashrc check karein."

    # 1. Back camera (0) se photo kheench
    try:
        subprocess.run(
            ["termux-camera-photo", "-c", "0", PHOTO_PATH],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15
        )
    except Exception as e:
        return f"Camera error: {e}"

    if not os.path.exists(PHOTO_PATH):
        return "Photo capture nahi hui. Termux:API camera permission allow karein."

    # 2. Image ko base64 mein convert karo
    try:
        with open(PHOTO_PATH, "rb") as f:
            img_b64 = base64.b64encode(f.read()).decode("utf-8")
    except Exception as e:
        return f"Photo read error: {e}"

    # 3. Gemini Vision API call
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = {
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": "image/jpeg", "data": img_b64}}
            ]
        }]
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        return f"Vision API error: {e}"
