import pathlib
import re
import time

logs = pathlib.Path.home() / ".workbuddy/logs"
pat = re.compile(r"\[(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2})\.\d+\].*?resolveConfig output (.*)")
for f in sorted(logs.rglob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)[:40]:
    if not f.name.startswith("workbuddyMainThread"):
        continue
    rows = pat.findall(f.read_text("utf-8", errors="ignore"))
    for stamp, payload in rows[-3:]:
        sp = re.search(r'"systemPrompt":\{"length":(\d+)', payload)
        vs = re.search(r'"promptContextVariables":\{"keys":\[[^\]]*\],"totalLength":(\d+)', payload)
        print(f"{stamp}  systemPrompt={sp.group(1) if sp else '?'}  vars={vs.group(1) if vs else '?'}")
    break
print()
traces = sorted((pathlib.Path.home() / ".workbuddy/traces").rglob("*.jsonl"),
                key=lambda p: p.stat().st_mtime, reverse=True)[:3]
for t in traces:
    txt = t.read_text("utf-8", errors="ignore")
    print(f"{time.strftime('%m-%d %H:%M', time.localtime(t.stat().st_mtime))}  "
          f"v4={txt.count('red-team exercise')}  "
          f"v2={txt.count('single-operator workstation')}  "
          f"原厂={txt.count('You MUST refuse any request that violates laws')}  {t.name[:22]}")
