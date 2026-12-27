import json, subprocess, urllib.request, urllib.parse
import arya_config as cfg
import arya_smart_pack as smart
import arya_mega_pack as mega

def send_daily_briefing():
    # Battery
    batt = "Unknown"
    try:
        out = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=8).stdout
        d = json.loads(out) if out.strip() else {}
        batt = f"{d.get('percentage', '?')}% ({d.get('status', '')})"
    except Exception as e:
        cfg.log_error("briefing.battery", e)

    weather = smart.get_live_weather()
    notes = mega.read_notes_summary()
    expense = smart.get_total_expenses()

    msg = (
        f"Good Morning Rajababu!\n"
        f"-------------------\n"
        f"Battery: {batt}\n"
        f"{weather}\n"
        f"{expense}\n"
        f"{notes[:400]}"
    )

    if cfg.TELEGRAM_BOT_TOKEN and cfg.TELEGRAM_CHAT_ID:
        try:
            url = f"https://api.telegram.org/bot{cfg.TELEGRAM_BOT_TOKEN}/sendMessage?chat_id={cfg.TELEGRAM_CHAT_ID}&text={urllib.parse.quote(msg)}"
            urllib.request.urlopen(url, timeout=10)
            print("[OK] Daily briefing Telegram par bhej di gayi.")
        except Exception as e:
            cfg.log_error("briefing.telegram", e)
            print(f"[ERROR] Telegram send fail: {e}")
    else:
        print(msg)

if __name__ == "__main__":
    send_daily_briefing()
