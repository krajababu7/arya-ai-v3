import os, re, time, subprocess

VOICE = "hi-IN-SwaraNeural"
OUT_MP3 = os.path.expanduser("~/.arya_reply.mp3")

def _clean(text):
    t = re.sub(r"[*_`#]+", " ", str(text))
    t = re.sub(r"\s+", " ", t).strip()
    return t

def speak_natural(text):
    clean = _clean(text)
    if not clean:
        return
    try:
        subprocess.run(
            ["edge-tts", "--voice", VOICE, "--text", clean[:400], "--write-media", OUT_MP3],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=12, check=True
        )
        # Play karo
        subprocess.run(
            ["termux-media-player", "play", OUT_MP3],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10
        )
        # Andaza: ~12 characters per second + 1.5s buffer taaki mic apni aawaz na sune
        est_sec = max(2.2, min(18.0, len(clean[:400]) / 12.0 + 1.5))
        time.sleep(est_sec)
        subprocess.run(
            ["termux-media-player", "stop"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5
        )
    except Exception:
        # Fallback: termux-tts-speak (ye khud wait karta hai)
        try:
            subprocess.run(["termux-tts-speak", clean[:300]], timeout=15)
        except Exception:
            pass
