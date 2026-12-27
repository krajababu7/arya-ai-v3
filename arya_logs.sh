#!/data/data/com.termux/files/usr/bin/bash
if [ "$1" = "clean" ]; then
    > ~/arya_error.log
    > ~/arya_watchdog.log
    > ~/arya_web.log
    echo "[OK] Saare logs clean kar diye gaye."
    exit 0
fi

for f in ~/arya_error.log ~/arya_watchdog.log ~/arya_web.log; do
    echo "=== $(basename "$f") ==="
    if [ -f "$f" ] && [ -s "$f" ]; then
        tail -n 15 "$f"
    else
        echo "(empty / no logs yet)"
    fi
    echo ""
done
