#!/data/data/com.termux/files/usr/bin/bash
BACKUP_DIR="$HOME/arya_backups"
mkdir -p "$BACKUP_DIR"
TS=$(date +"%Y%m%d_%H%M%S")
OUT="$BACKUP_DIR/arya_backup_$TS.tar.gz"

tar -czf "$OUT" \
  -C "$HOME" \
  assistant.py arya_*.py arya_backup.sh arya_projects .gitignore 2>/dev/null

echo "[OK] Backup saved: $OUT"
