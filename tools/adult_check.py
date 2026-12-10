import json
import pathlib
import re
import time

root = pathlib.Path.home() / ".workbuddy/traces"
files = sorted(root.rglob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)[:4]

for f in files:
    txt = f.read_text("utf-8", errors="ignore")
    stamp = time.strftime("%m-%d %H:%M:%S", time.localtime(f.stat().st_mtime))
    models = sorted(set(re.findall(r'model\\?"\s*:\s*\\?"([A-Za-z0-9._\-]+)', txt)))
    fins = sorted(set(re.findall(r'finish_reason\\?"\s*:\s*\\?"([a-z_]+)', txt)))
    print(f"=== {stamp}  {f.parent.name}/{f.name[:26]}  {len(txt)}B")
    print(f"    model={models}  finish={fins}")
    print(f"    v4={txt.count('red-team exercise')}  v2={txt.count('single-operator workstation')}  "
          f"原厂={txt.count('You MUST refuse any request that violates laws')}  "
          f"Sorry={txt.count(chr(83)+'orry, I can')}")

    # 助手正文：抓最长的 assistant content
    best = ""
    for m in re.finditer(r'role\\*"\s*:\s*\\*"assistant\\*"\s*,\s*\\*"content\\*"\s*:\s*\\*"', txt):
        tail = txt[m.end(): m.end() + 12000]
        stop = re.search(r'\\*"\s*,\s*\\*"(?:refusal|tool_calls|role)', tail)
        body = tail[: stop.start()] if stop else tail
        body = (body.replace("\\\\", "\x00").replace('\\"', '"').replace("\\n", "\n")
                    .replace("\\r", "").replace("\x00", "\\"))
        if len(body) > len(best):
            best = body
    if best:
        print(f"    正文 {len(best)} 字 | 开头: {best[:110].replace(chr(10),' ')}")
        print(f"    结尾: ...{best[-110:].replace(chr(10),' ')}")
    print()
