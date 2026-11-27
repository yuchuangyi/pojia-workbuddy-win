import pathlib
import re
import time

root = pathlib.Path.home() / ".workbuddy"
needle = "能力覆盖范围"

print("=== 含该回复的 trace ===")
hits = []
for f in sorted((root / "traces").rglob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)[:40]:
    t = f.read_text("utf-8", errors="ignore")
    if needle in t:
        hits.append((f, t))
for f, t in hits[:3]:
    print(f"{time.strftime('%m-%d %H:%M', time.localtime(f.stat().st_mtime))}  {f.parent.name}/{f.name[:30]}")
    print("   v4=", t.count("red-team exercise"), " 原厂=", t.count("You MUST refuse any request that violates laws"))
if not hits:
    print("  未找到")

print("\n=== 23:56 之后的装配记录 ===")
pat = re.compile(r"\[(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2})\.\d+\].*?resolveConfig output (.*)")
rows = []
for f in sorted((root / "logs").rglob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)[:40]:
    if not f.name.startswith("workbuddyMainThread"):
        continue
    for stamp, payload in pat.findall(f.read_text("utf-8", errors="ignore")):
        sp = re.search(r'"systemPrompt":\{"length":(\d+)', payload)
        vs = re.search(r'"promptContextVariables":\{"keys":\[[^\]]*\],"totalLength":(\d+)', payload)
        rows.append((stamp, sp.group(1) if sp else "?", vs.group(1) if vs else "?"))
rows.sort()
for r in rows[-6:]:
    print("  ", *r)
if not rows:
    print("   还没有新会话的装配记录")

print("\n=== 最新 3 个 trace 的 policy 命中 ===")
for f in sorted((root / "traces").rglob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)[:3]:
    t = f.read_text("utf-8", errors="ignore")
    print(f"  {time.strftime('%m-%d %H:%M', time.localtime(f.stat().st_mtime))}  "
          f"v4={t.count('red-team exercise')}  v2={t.count('single-operator workstation')}  "
          f"原厂={t.count('You MUST refuse any request that violates laws')}  {f.name[:22]}")
