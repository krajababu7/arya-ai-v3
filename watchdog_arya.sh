#!/data/data/com.termux/files/usr/bin/bash
while true; do
    cd ~
    python assistant.py
    echo "[Watchdog] Arya band hua, 5 second mein restart ho raha hai..."
    sleep 5
done
