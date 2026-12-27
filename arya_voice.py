import os, subprocess
import arya_config as cfg

VOICE = "hi-IN-SwaraNeural"  # Male ke liye: "hi-IN-MadhurNeural"
OUT_MP3 = os.path.join(cfg.HOME, "arya_reply.mp3")

def speak_natural(text):
    clean = str(text).strip()
    if not clean:
        return
    try:
        # Generate natural neural audio via edge-tts
        subprocess.run(
            ["edge-tts", "--voice", VOICE, "--text", clean[:400], "--write-media", OUT_MP3],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=12, check=True
        )
        # Play using termux-media-player (or mpv if installed)
        subprocess.run(
            ["termux-media-player", "play", OUT_MP3],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15
        )
    except Exception as e:
        cfg.log_error("arya_voice.edge_tts", e)
        # Fallback to built-in Termux TTS
        try:
            subprocess.run(["termux-tts-speak", clean[:400]], timeout=15)
        except Exception:
            pass
