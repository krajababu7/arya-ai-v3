import os, re, datetime, urllib.request, urllib.parse
import arya_config as cfg

def get_live_weather(city=""):
    try:
        loc = urllib.parse.quote(city.strip()) if city.strip() else ""
        url = f"https://wttr.in/{loc}?format=3"
        req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
        data = urllib.request.urlopen(req, timeout=8).read().decode("utf-8").strip()
        return f"Aaj ka mausam: {data}" if data else "Mausam ki jaankari nahi mil paayi."
    except Exception as e:
        cfg.log_error("arya_smart_pack.weather", e)
        return "Abhi weather server se connect nahi ho pa raha."

def add_smart_expense(text):
    m = re.search(r"(\d+(?:\.\d{1,2})?)", text)
    if not m:
        return "Amount samajh nahi aaya. Jaise boliye: 50 rupaye chai."
    amount = float(m.group(1))
    clean = re.sub(r"(\d+(?:\.\d{1,2})?)", "", text)
    for w in ["rupaye", "rupees", "rs", "kharcha", "expense", "add", "likho", "save"]:
        clean = re.sub(rf"\b{w}\b", "", clean, flags=re.IGNORECASE)
    item = " ".join(clean.split()).strip() or "General"
    ts = datetime.datetime.now().strftime("%Y-%m-%d %I:%M %p")
    line = f"[{ts}] {amount:.0f} | {item}\n"
    try:
        with open(cfg.EXPENSE_FILE, "a", encoding="utf-8") as f:
            f.write(line)
        return f"Kharcha save kiya: {amount:.0f} rupaye ({item})"
    except Exception as e:
        cfg.log_error("arya_smart_pack.add_expense", e)
        return "Kharcha save karne mein dikkat aayi."

def get_total_expenses():
    if not os.path.exists(cfg.EXPENSE_FILE):
        return "Abhi koi kharcha record nahi hua hai."
    total = 0.0
    count = 0
    try:
        with open(cfg.EXPENSE_FILE, "r", encoding="utf-8") as f:
            for line in f:
                m = re.search(r"\]\s*(\d+(?:\.\d{1,2})?)", line)
                if m:
                    total += float(m.group(1))
                    count += 1
        return f"Total {count} entries mein aapka kharcha {total:.0f} rupaye hai."
    except Exception as e:
        cfg.log_error("arya_smart_pack.total_expense", e)
        return "Kharcha calculate karne mein error aaya."
