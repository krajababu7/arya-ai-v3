import json, urllib.request
import arya_config as cfg

def ask_ai(prompt, timeout=15):
    # 1. Primary: Gemini
    if cfg.GEMINI_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={cfg.GEMINI_API_KEY}"
            payload = {"contents": [{"parts": [{"text": prompt}]}]}
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            res = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
            return res["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e:
            cfg.log_error("arya_ai.gemini", e)

    # 2. Fallback 1: Groq
    if cfg.GROQ_API_KEY:
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            payload = {
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "user", "content": prompt}]
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {cfg.GROQ_API_KEY}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            res = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
            return res["choices"][0]["message"]["content"].strip()
        except Exception as e:
            cfg.log_error("arya_ai.groq", e)

    # 3. Fallback 2: OpenRouter
    if cfg.OPENROUTER_API_KEY:
        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            payload = {
                "model": "meta-llama/llama-3.1-8b-instruct:free",
                "messages": [{"role": "user", "content": prompt}]
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {cfg.OPENROUTER_API_KEY}",
                    "Content-Type": "application/json"
                },
                method="POST"
            )
            res = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
            return res["choices"][0]["message"]["content"].strip()
        except Exception as e:
            cfg.log_error("arya_ai.openrouter", e)

    return "Abhi koi bhi AI server response nahi de raha hai."
