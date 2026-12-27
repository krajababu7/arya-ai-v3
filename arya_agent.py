import arya_music
import re
import json
import arya_ai
import arya_db as db
import arya_smart_pack as smart
import arya_ultra_pack as ultra
import arya_mega_pack as mega
import arya_config as cfg

TOOLS_PROMPT = """Tum ARYA v3.0 Agent ho. User ka message padho aur SIRF ek valid JSON return karo (bina markdown ``` ke).
Available tools:
- {"tool": "weather", "arg": "city ya empty"}
- {"tool": "add_expense", "arg": "amount aur item, jaise 50 rupaye chai"}
- {"tool": "total_expense", "arg": ""}
- {"tool": "save_note", "arg": "note text"}
- {"tool": "read_notes", "arg": ""}
- {"tool": "play_song", "arg": "song ya singer ka naam"}
- {"tool": "open_app", "arg": "app name jaise free fire, whatsapp, youtube, instagram"}
- {"tool": "save_fact", "arg": "permanent fact ya preference yaad rakhne ke liye"}
- {"tool": "recall_fact", "arg": "search keyword ya empty"}
- {"tool": "add_task", "arg": "task title"}
- {"tool": "list_tasks", "arg": ""}
- {"tool": "chat", "arg": "short Hinglish reply"}

User: """

def run_agent(user_text):
    try:
        raw = arya_ai.ask_ai(TOOLS_PROMPT + user_text, use_memory=False).strip()
        # Clean markdown fences if AI adds any
        if raw.startswith("```"):
            raw = raw.strip("`").replace("json", "", 1).strip()
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        plan = json.loads(m.group(0)) if m else {"tool": "chat", "arg": raw}
        tool = plan.get("tool", "chat")
        arg = str(plan.get("arg", "")).strip()

        if tool == "weather": return smart.get_live_weather(arg)
        if tool == "add_expense": return smart.add_smart_expense(arg or user_text)
        if tool == "total_expense": return smart.get_total_expenses()
        if tool == "save_note": return mega.save_smart_note(arg or user_text)
        if tool == "read_notes": return mega.read_notes_summary()
        if tool == "play_song": return arya_music.play_youtube_song(arg)
        if tool == "open_app": return ultra.smart_open_app(arg)
        if tool == "save_fact": return db.save_fact(arg or user_text)
        if tool == "recall_fact": return db.recall_facts(arg)
        if tool == "add_task": return db.add_task(arg or user_text)
        if tool == "list_tasks": return db.list_tasks()
        return arg if arg else arya_ai.ask_ai(user_text)
    except Exception as e:
        cfg.log_error("arya_agent.run", e)
        return arya_ai.ask_ai(user_text)
