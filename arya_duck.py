import json, subprocess

_saved_vol = None

def _get_music_vol():
    try:
        raw = subprocess.check_output(["termux-volume"], text=True, stderr=subprocess.DEVNULL, timeout=5)
        for item in json.loads(raw):
            if item.get("stream") == "music":
                return int(item.get("volume", 8))
    except Exception:
        pass
    return None

def _set_music_vol(val):
    try:
        subprocess.run(
            ["termux-volume", "music", str(max(0, min(15, int(val))))],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5
        )
    except Exception:
        pass

def duck(target=3):
    global _saved_vol
    cur = _get_music_vol()
    if cur is not None and cur > target:
        _saved_vol = cur
        _set_music_vol(target)

def restore():
    global _saved_vol
    if _saved_vol is not None:
        _set_music_vol(_saved_vol)
        _saved_vol = None
