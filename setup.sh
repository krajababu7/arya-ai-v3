#!/data/data/com.termux/files/usr/bin/bash
echo "======================================"
echo "   ARYA AI PRO v3.0 - AUTO SETUP"
echo "======================================"
pkg update -y && pkg install python git termux-api -y
pip install -r requirements.txt --quiet

read -p "Gemini API Key: " GEM_KEY
read -p "Groq API Key: " GROQ_KEY
read -p "OpenRouter API Key (Optional): " OR_KEY
read -p "Telegram Bot Token (Optional): " TG_TOKEN
read -p "Telegram Chat ID (Optional): " TG_CHAT

{
  echo ""
  echo "# --- ARYA AI v3.0 KEYS ---"
  [ -n "$GEM_KEY" ] && echo "export GEMINI_API_KEY=\"$GEM_KEY\""
  [ -n "$GROQ_KEY" ] && echo "export GROQ_API_KEY=\"$GROQ_KEY\""
  [ -n "$OR_KEY" ] && echo "export OPENROUTER_API_KEY=\"$OR_KEY\""
  [ -n "$TG_TOKEN" ] && echo "export ARYA_TG_TOKEN=\"$TG_TOKEN\""
  [ -n "$TG_CHAT" ] && echo "export ARYA_TG_CHAT_ID=\"$TG_CHAT\""
} >> ~/.bashrc

source ~/.bashrc
python arya_check.py
echo "[DONE] Start karne ke liye: source ~/.bashrc && python assistant.py"
