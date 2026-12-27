import os, re, time, subprocess

VOICE = "hi-IN-SwaraNeural"
OUT_MP3 = os.path.expanduser("~/.arya_reply.mp3")

# Hinglish shabdon ko sahi Hindi uchcharan ke liye map karo
PRONUNCIATION_MAP = {
    r"\bdene\b": "देने",
    r"\blene\b": "लेने",
    r"\bkarne\b": "करने",
    r"\bjaane\b": "जाने",
    r"\baane\b": "आने",
    r"\bke liye\b": "के लिए",
    r"\bliye\b": "लिए",
    r"\bhoon\b": "हूँ",
    r"\bhun\b": "हूँ",
    r"\bhain\b": "हैं",
    r"\bhai\b": "है",
    r"\bmain\b": "मैं",
    r"\bmein\b": "में",
    r"\baapke\b": "आपके",
    r"\baapki\b": "आपकी",
    r"\baapko\b": "आपको",
    r"\bmujhe\b": "मुझे",
    r"\btumhe\b": "तुम्हें",
    r"\btumko\b": "तुमको",
    r"\bkisne\b": "किसने",
    r"\bsawalon\b": "सवालों",
    r"\bjawab\b": "जवाब",
    r"\bmadad\b": "मदद",
    r"\bsakti\b": "सकती",
    r"\brahi\b": "रही",
    r"\brahe\b": "रहे",
    r"\bboli\b": "बोली",
    r"\bboliye\b": "बोलिए",
    r"\bbatayiye\b": "बताइए",
    r"\bbataiye\b": "बताइए",
    r"\btaiyar\b": "तैयार",
}

def _clean(text):
    t = re.sub(r"[*_`#]+", " ", str(text))
    t = re.sub(r"\s+", " ", t).strip()
    for pattern, hindi in PRONUNCIATION_MAP.items():
        t = re.sub(pattern, hindi, t, flags=re.IGNORECASE)
    return t

def speak_natural(text):
    clean = _clean(text)
    if not clean:
        return
    for _ in range(2):
        try:
            subprocess.run(
                [
                    "edge-tts",
                    "--voice", VOICE,
                    "--rate=-5%",
                    "--text", clean[:400],
                    "--write-media", OUT_MP3
                ],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20, check=True
            )
            subprocess.run(
                ["termux-media-player", "play", OUT_MP3],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10
            )
            est_sec = max(2.2, min(18.0, len(clean[:400]) / 11.0 + 1.5))
            time.sleep(est_sec)
            subprocess.run(
                ["termux-media-player", "stop"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5
            )
            return
        except Exception:
            time.sleep(0.5)

    try:
        subprocess.run(["termux-tts-speak", clean[:300]], timeout=15)
    except Exception:
        pass
