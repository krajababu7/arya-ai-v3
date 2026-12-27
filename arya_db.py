import os, sqlite3, datetime
import arya_config as cfg

DB_PATH = os.path.join(cfg.HOME, "arya_v3.db")

def _conn():
    c = sqlite3.connect(DB_PATH)
    c.execute("""CREATE TABLE IF NOT EXISTS memories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        fact TEXT NOT NULL,
        created_at TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        run_time TEXT NOT NULL,
        done INTEGER DEFAULT 0
    )""")
    c.commit()
    return c

def save_fact(fact):
    try:
        c = _conn()
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        c.execute("INSERT INTO memories (fact, created_at) VALUES (?, ?)", (fact.strip(), ts))
        c.commit()
        c.close()
        return f"Yaad rakh liya: {fact.strip()}"
    except Exception as e:
        cfg.log_error("arya_db.save_fact", e)
        return "Memory save karne mein error aaya."

def recall_facts(query=""):
    try:
        c = _conn()
        if query.strip():
            rows = c.execute(
                "SELECT fact FROM memories WHERE fact LIKE ? ORDER BY id DESC LIMIT 5",
                (f"%{query.strip()}%",)
            ).fetchall()
        else:
            rows = c.execute("SELECT fact FROM memories ORDER BY id DESC LIMIT 5").fetchall()
        c.close()
        if not rows:
            return "Is baare mein koi saved memory nahi mili."
        return "Saved memories:\n" + "\n".join([f"- {r[0]}" for r in rows])
    except Exception as e:
        cfg.log_error("arya_db.recall_facts", e)
        return "Memory padhne mein error aaya."

def add_task(title, run_time="Today"):
    try:
        c = _conn()
        c.execute("INSERT INTO tasks (title, run_time, done) VALUES (?, ?, 0)", (title.strip(), run_time))
        c.commit()
        c.close()
        return f"Task save hua: {title.strip()} ({run_time})"
    except Exception as e:
        cfg.log_error("arya_db.add_task", e)
        return "Task save karne mein error aaya."

def list_tasks():
    try:
        c = _conn()
        rows = c.execute("SELECT id, title, run_time FROM tasks WHERE done=0 ORDER BY id DESC LIMIT 10").fetchall()
        c.close()
        if not rows:
            return "Abhi koi pending task nahi hai."
        return "Pending Tasks:\n" + "\n".join([f"{r[0]}. {r[1]} ({r[2]})" for r in rows])
    except Exception as e:
        cfg.log_error("arya_db.list_tasks", e)
        return "Tasks padhne mein error aaya."
