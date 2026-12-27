import os, json, subprocess, urllib.parse, urllib.request, re

RVX_PACKAGES = [
    "app.rvx.android.youtube",
    "app.revanced.android.youtube",
    "com.rvx.android.youtube",
]

STATE_FILE = os.path.expanduser("~/.arya_last_song.json")
NOISE_WORDS = [
    "youtube kholo", "youtube", "usmein", "usme", "kholo", "play",
    "karo", "chala", "banao", "sunao", "arya", "hey", "cut", "kar",
    "diya", "hun", "hoon", "aur", "dusra", "doosra", "next", "change",
    "alag", "agla", "wala", "koi", "achcha", "achha", "badlo", "badal",
    "song", "gaana", "gana", "gane", "music"
]

def _open_in_rvx(url):
    for pkg in RVX_PACKAGES:
        # FLAG_ACTIVITY_NEW_TASK | FLAG_ACTIVITY_CLEAR_TOP se purana video hat kar naya play hota hai
        res = subprocess.run(
            [
                "am", "start",
                "-a", "android.intent.action.VIEW",
                "-d", url,
                "-p", pkg,
                "-f", "0x14000000",
                "--activity-clear-top"
            ],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10
        )
        if res.returncode == 0:
            return True
    subprocess.run(["termux-open-url", url], timeout=10)
    return False

def _save_state(ids, idx, query):
    try:
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"ids": ids, "idx": idx, "query": query}, f)
    except Exception:
        pass

def _load_state():
    try:
        if os.path.exists(STATE_FILE):
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {"ids": [], "idx": -1, "query": "hindi song"}

def _clean_query(text):
    q = str(text).lower()
    for w in NOISE_WORDS:
        q = re.sub(rf"\b{re.escape(w)}\b", " ", q)
    q = re.sub(r"\s+", " ", q).strip()
    return q

def _search_ids(query):
    encoded = urllib.parse.quote_plus(query)
    search_url = f"https://www.youtube.com/results?search_query={encoded}"
    req = urllib.request.Request(search_url, headers={"User-Agent": "Mozilla/5.0"})
    html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")
    raw_ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
    return list(dict.fromkeys(raw_ids))[:10]

def play_youtube_song(raw_text):
    text_low = str(raw_text).lower()
    is_next = any(k in text_low for k in ["dusra", "doosra", "next", "change", "alag", "agla", "badlo", "badal"])
    cleaned = _clean_query(raw_text)
    st = _load_state()

    # Case 1: "dusra song" / "next song"
    if is_next and not cleaned and st.get("ids"):
        ids = st["ids"]
        idx = (st.get("idx", 0) + 1) % len(ids)
        q = st.get("query", "song")
        _save_state(ids, idx, q)
        _open_in_rvx(f"https://www.youtube.com/watch?v={ids[idx]}")
        return f"RVX par agla '{q}' play kar rahi hoon ({idx + 1}/{len(ids)})."

    # Case 2: Naya song search
    q = cleaned or (st.get("query") if is_next else "hindi song") or "hindi song"
    try:
        ids = _search_ids(q + " song")
        if ids:
            if is_next and q == st.get("query") and st.get("ids"):
                idx = (st.get("idx", 0) + 1) % len(ids)
            else:
                idx = 0
            _save_state(ids, idx, q)
            _open_in_rvx(f"https://www.youtube.com/watch?v={ids[idx]}")
            return f"RVX par '{q}' play kar rahi hoon ({idx + 1}/{len(ids)})."
    except Exception:
        pass

    fallback_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote_plus(q)}"
    _open_in_rvx(fallback_url)
    return f"RVX par '{q}' search khol diya hai."
