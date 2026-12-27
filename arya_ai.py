import os, json, urllib.request
import arya_config as cfg

MEM_FILE = os.path.join(cfg.HOME, "arya_memory.json")

def _load_mem():
    if not os.path.exists(MEM_FILE):
        return []
    try:
        with open(MEM_FILE, "r", encoding="utf-8") as f:
            return json.load(f)[-6:]
    except Exception:
        return []

def _save_mem(user_msg, bot_msg):
    mem = _load_mem()
    mem.append({"user": user_msg[:300], "arya": bot_msg[:300]})
    try:
        with open(MEM_FILE, "w", encoding="utf-8") as f:
            json.dump(mem[-6:], f, ensure_ascii=False, indent=2)
    except Exception as e:
        cfg.log_error("arya_ai.save_mem", e)

def clear_memory():
    try:
        if os.path.exists(MEM_FILE):
            os.remove(MEM_FILE)
        return "Memory clear kar di hai."
    except Exception as e:
        cfg.log_error("arya_ai.clear_mem", e)
        return "Memory clear karne mein error aaya."

def ask_ai(prompt, timeout=15, use_memory=True):
    full_prompt = prompt
    if use_memory:
        hist = _load_mem()
        if hist:
            ctx = "\n".join([f"User: {h['user']}\nArya: {h['arya']}" for h in hist if isinstance(h, dict) and 'user' in h and 'arya' in h])
            full_prompt = f"Pichli baat:\n{ctx}\n\nNaya sawal: {prompt}\nShort Hinglish mein jawab do."

    reply = None
    # 1. Primary: Gemini
    if cfg.GEMINI_API_KEY:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={cfg.GEMINI_API_KEY}"
            payload = {"contents": [{"parts": [{"text": full_prompt}]}]}
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            res = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
            reply = res["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception as e:
            cfg.log_error("arya_ai.gemini", e)

    # 2. Fallback 1: Groq
    if not reply and cfg.GROQ_API_KEY:
        try:
            url = "https://api.groq.com/openai/v1/chat/completions"
            payload = {
                "model": "qwen/qwen3.8-27b",
                "messages": [{"role": "user", "content": full_prompt}]
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Authorization": f"Bearer {cfg.GROQ_API_KEY}", "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
                method="POST"
            )
            res = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
            reply = res["choices"][0]["message"]["content"].strip()
        except Exception as e:
            cfg.log_error("arya_ai.groq", e)

    # 3. Fallback 2: OpenRouter
    if not reply and cfg.OPENROUTER_API_KEY:
        try:
            url = "https://openrouter.ai/api/v1/chat/completions"
            payload = {
                "model": "openrouter/auto",
                "messages": [{"role": "user", "content": full_prompt}]
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Authorization": f"Bearer {cfg.OPENROUTER_API_KEY}", "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
                method="POST"
            )
            res = json.loads(urllib.request.urlopen(req, timeout=timeout).read().decode())
            reply = res["choices"][0]["message"]["content"].strip()
        except Exception as e:
            cfg.log_error("arya_ai.openrouter", e)

    if reply:
        if use_memory:
            _save_mem(prompt, reply)
        return reply
    return "Abhi koi bhi AI server response nahi de raha hai."
