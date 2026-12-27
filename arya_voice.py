import os, re, time, json, subprocess, urllib.request

EDGE_VOICE = "hi-IN-SwaraNeural"
CARTESIA_VOICE_DEFAULT = "9626c31c-bec5-4cca-baa8-f8ba9e84c8bc"
OUT_MP3 = os.path.expanduser("~/.arya_reply.mp3")
OUT_MP3 = os.path.expanduser("~/.arya_reply.wav")

PRONUNCIATION_MAP = {
    r"\bdene\b": "देने", r"\blene\b": "लेने", r"\bkarne\b": "करने",
    r"\bjaane\b": "जाने", r"\baane\b": "आने", r"\bke liye\b": "के लिए",
    r"\bliye\b": "लिए", r"\bhoon\b": "हूँ", r"\bhun\b": "हूँ",
    r"\bhain\b": "हैं", r"\bhai\b": "है", r"\bmain\b": "मैं",
    r"\bmein\b": "में", r"\baapke\b": "आपके", r"\baapki\b": "आपकी",
    r"\baapko\b": "आपको", r"\bmujhe\b": "मुझे", r"\btumhe\b": "तुम्हें",
    r"\btumko\b": "तुमको", r"\bkisne\b": "किसने", r"\bsawalon\b": "सवालों",
    r"\bjawab\b": "जवाब", r"\bmadad\b": "मदद", r"\bsakti\b": "सकती",
    r"\brahi\b": "रही", r"\brahe\b": "रहे", r"\bboli\b": "बोली",
    r"\bboliye\b": "बोलिए", r"\bbatayiye\b": "बताइए", r"\bbataiye\b": "बताइए",
    r"\btaiyar\b": "तैयार",
}

def _clean(text):
    t = re.sub(r"[*_`#]+", " ", str(text))
    t = re.sub(r"\s+", " ", t).strip()
    for pattern, hindi in PRONUNCIATION_MAP.items():
        t = re.sub(pattern, hindi, t, flags=re.IGNORECASE)
    return t

def _play_audio(path, clean_text):
    subprocess.run(
        ["termux-media-player", "play", path],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10
    )
    est_sec = max(2.2, min(18.0, len(clean_text) / 11.0 + 1.5))
    time.sleep(est_sec)
    subprocess.run(
        ["termux-media-player", "stop"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5
    )

def _speak_cartesia(clean_text):
    api_key = os.environ.get("CARTESIA_API_KEY", "").strip()
    voice_id = os.environ.get("CARTESIA_VOICE_ID", CARTESIA_VOICE_DEFAULT).strip()
    if not api_key or not voice_id:
        return False

    url = "https://api.cartesia.ai/tts/bytes"
    payload = {
        "model_id": "sonic-latest",
        "transcript": clean_text[:400],
        "voice": {"mode": "id", "id": voice_id},
        "output_format": {
            "container": "mp3",
            "bit_rate": 128000,
            "sample_rate": 24000
        },
        "language": "hi"
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "X-API-Key": api_key,
            "Cartesia-Version": "2024-06-10",
            "Content-Type": "application/json"
        }
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        with open(OUT_MP3, "wb") as f:
            f.write(resp.read())
    _play_audio(OUT_MP3, clean_text[:400])
    return True

def speak_natural(text):
    clean = _clean(text)
    if not clean:
        return

    # 1. Pehle Cartesia try karo
    try:
        if _speak_cartesia(clean):
            return
    except Exception:
        pass

    # 2. Fallback: edge-tts
    for _ in range(2):
        try:
            subprocess.run(
                [
                    "edge-tts", "--voice", EDGE_VOICE, "--rate=-5%",
                    "--text", clean[:400], "--write-media", OUT_MP3
                ],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20, check=True
            )
            _play_audio(OUT_MP3, clean[:400])
            return
        except Exception:
            time.sleep(0.5)

    # 3. Last fallback: termux-tts-speak
    try:
        subprocess.run(["termux-tts-speak", clean[:300]], timeout=15)
    except Exception:
        pass
