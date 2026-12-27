import subprocess, urllib.parse, urllib.request, re

RVX_PACKAGES = [
    "app.rvx.android.youtube",
    "app.revanced.android.youtube",
    "com.rvx.android.youtube",
]

def _open_in_rvx(url):
    for pkg in RVX_PACKAGES:
        res = subprocess.run(
            ["am", "start", "-p", pkg, "-a", "android.intent.action.VIEW", "-d", url],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10
        )
        if res.returncode == 0:
            return True
    # Fallback: default handler se open karo
    subprocess.run(["termux-open-url", url], timeout=10)
    return False

def play_youtube_song(query):
    q = str(query).strip() or "latest hindi song"
    encoded = urllib.parse.quote_plus(q)
    search_url = f"https://www.youtube.com/results?search_query={encoded}"
    try:
        req = urllib.request.Request(search_url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")
        ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        if ids:
            url = f"https://www.youtube.com/watch?v={ids[0]}"
            if _open_in_rvx(url):
                return f"RVX YouTube par '{q}' play kar rahi hoon."
            return f"YouTube par '{q}' open kar diya hai."
    except Exception:
        pass

    try:
        _open_in_rvx(search_url)
        return f"RVX YouTube par '{q}' search khol diya hai."
    except Exception as e:
        return f"Open karne mein error aaya: {e}"
