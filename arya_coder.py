import os, re, json, subprocess, urllib.request
from datetime import datetime

WORKSPACE = os.path.expanduser("~/arya_projects")
os.makedirs(WORKSPACE, exist_ok=True)

def _call_gemini(prompt):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None, "GEMINI_API_KEY set nahi hai."
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        txt = data["candidates"][0]["content"]["parts"][0]["text"]
        return txt, None
    except Exception as e:
        return None, str(e)

def _extract_code(text):
    m = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return text.strip()

def _run_script(path):
    try:
        res = subprocess.run(
            ["python", path],
            capture_output=True, text=True, timeout=20
        )
        return res.returncode, res.stdout.strip(), res.stderr.strip()
    except subprocess.TimeoutExpired:
        return -1, "", "Script timed out (20s)."
    except Exception as e:
        return -1, "", str(e)

def auto_code(task, max_retries=2):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    script_path = os.path.join(WORKSPACE, f"auto_{ts}.py")

    prompt = (
        "Tum ek expert Python developer ho jo Termux (Android) par kaam kar raha hai. "
        "Sirf executable Python code likho (markdown code block mein), koi extra explanation nahi. "
        "Standard library prefer karo taaki pip install error na aaye.\n\n"
        f"Task: {task}"
    )

    code_text, err = _call_gemini(prompt)
    if err:
        return f"Auto-Coder API error: {err}"

    code = _extract_code(code_text)

    for attempt in range(max_retries + 1):
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(code + "\n")

        rc, out, stderr = _run_script(script_path)
        if rc == 0:
            summary = out[:200] if out else "Script bina kisi output ke successfully chal gayi."
            return f"Auto-Coder done! File: {script_path}\nOutput: {summary}"

        if attempt < max_retries:
            fix_prompt = (
                "Neeche diye gaye Python script mein error aaya hai. "
                "Ise fix karke sirf poora corrected Python code do.\n\n"
                f"Code:\n```python\n{code}\n```\n\nError:\n{stderr}"
            )
            fixed_text, fix_err = _call_gemini(fix_prompt)
            if fix_err:
                return f"Fix API error: {fix_err}\nLast error: {stderr[:180]}"
            code = _extract_code(fixed_text)
        else:
            return f"Auto-Coder failed ({max_retries + 1} tries). File: {script_path}\nError: {stderr[:220]}"

    return "Auto-Coder complete."
