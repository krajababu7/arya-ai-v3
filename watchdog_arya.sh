#!/data/data/com.termux/files/usr/bin/bash
cd ~
BRIEFING_FLAG="$HOME/.arya_last_briefing"
ALERT_FLAG="$HOME/.arya_last_low_alert"

send_tg() {
    if [ -n "$ARYA_TG_TOKEN" ] && [ -n "$ARYA_TG_CHAT_ID" ]; then
        curl -s -X POST "https://api.telegram.org/bot${ARYA_TG_TOKEN}/sendMessage" \
            -d "chat_id=${ARYA_TG_CHAT_ID}" \
            -d "text=$1" >/dev/null 2>&1
    fi
}

while true; do
    # 1. Start Arya if not running
    if ! pgrep -f "python.*assistant.py" >/dev/null 2>&1; then
        nohup python ~/assistant.py >> ~/arya_watchdog.log 2>&1 &
    fi

    # 2. Morning Auto-Briefing (07:00 - 07:15 AM, once per day)
    TODAY=$(date +%Y-%m-%d)
    HOUR=$(date +%H)
    if [ "$HOUR" = "07" ] && [ "$(cat "$BRIEFING_FLAG" 2>/dev/null)" != "$TODAY" ]; then
        python ~/arya_briefing.py >/dev/null 2>&1 &
        echo "$TODAY" > "$BRIEFING_FLAG"
    fi

    # 3. Low Battery Alert (<=15% and discharging, once per 30 mins)
    BATT_JSON=$(termux-battery-status 2>/dev/null)
    if [ -n "$BATT_JSON" ]; then
        PCT=$(echo "$BATT_JSON" | python -c "import sys,json; d=json.load(sys.stdin); print(d.get('percentage',100))" 2>/dev/null)
        STATUS=$(echo "$BATT_JSON" | python -c "import sys,json; d=json.load(sys.stdin); print(d.get('status',''))" 2>/dev/null)
        if [ -n "$PCT" ] && [ "$PCT" -le 15 ] && [ "$STATUS" != "CHARGING" ]; then
            NOW=$(date +%s)
            LAST=$(cat "$ALERT_FLAG" 2>/dev/null || echo 0)
            if [ $((NOW - LAST)) -ge 1800 ]; then
                send_tg "Arya Alert: Phone battery kam hai (${PCT}%). Charge par laga lo!"
                echo "$NOW" > "$ALERT_FLAG"
            fi
        fi
    fi

    # 4. Storage Alert (>90% used)
    USED=$(df /data 2>/dev/null | awk 'NR==2 {print $5}' | tr -d '%')
    if [ -n "$USED" ] && [ "$USED" -ge 90 ]; then
        send_tg "Arya Alert: Phone storage ${USED}% bhar chuka hai!"
    fi

    sleep 60
done
