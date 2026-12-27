#!/data/data/com.termux/files/usr/bin/bash
cd ~
if [ ! -d ".git" ]; then
    echo "Git repo initialized nahi hai. Pehle git init aur remote add karo."
    exit 1
fi
git add assistant.py arya_*.py watchdog_arya.sh git_sync.sh ARYA_COMMANDS.md .gitignore 2>/dev/null
if git diff --cached --quiet; then
    echo "Koi naya change nahi mila. Sab up-to-date hai."
else
    TS=$(date "+%Y-%m-%d %H:%M")
    git commit -m "Arya Auto-Sync: $TS"
    git push origin main 2>&1 || echo "Commit ho gaya, par push fail hua (internet ya GitHub remote check karo)."
fi
