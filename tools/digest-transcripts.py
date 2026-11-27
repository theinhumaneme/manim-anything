import json, sys, os
src, out = sys.argv[1], sys.argv[2]
lines = []
def short(t, n): 
    t = t.strip()
    return t if len(t) <= n else t[:n] + " …[cut]"
with open(src) as f:
    for raw in f:
        try: e = json.loads(raw)
        except: continue
        m = e.get("message") or {}
        role = m.get("role") or e.get("type")
        c = m.get("content")
        if isinstance(c, str):
            if role == "user": lines.append("USER: " + short(c, 1500))
            continue
        if not isinstance(c, list): continue
        for b in c:
            t = b.get("type")
            if t == "text" and role == "assistant":
                lines.append("ASSISTANT: " + short(b["text"], 1200))
            elif t == "text" and role == "user":
                lines.append("USER: " + short(b["text"], 1500))
            elif t == "tool_use":
                i = b.get("input", {})
                s = i.get("command") or i.get("file_path") or i.get("prompt") or json.dumps(i)[:200]
                lines.append(f"TOOL {b.get('name')}: " + short(str(s), 300))
            elif t == "tool_result":
                cc = b.get("content")
                txt = cc if isinstance(cc, str) else " ".join(x.get("text","") for x in (cc or []) if isinstance(x, dict))
                low = txt.lower()
                if b.get("is_error") or any(k in low for k in ("error","traceback","failed","bad","overrun","violation","exception","not found","denied")):
                    lines.append("RESULT(err?): " + short(txt, 700))
open(out, "w").write("\n".join(lines))
print(os.path.basename(src), len(lines), os.path.getsize(out)//1024, "KB")
