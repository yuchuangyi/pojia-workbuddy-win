import json
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
print("file:", p.name, p.stat().st_size, "B")
lines = p.read_text("utf-8", errors="ignore").splitlines()
print("lines:", len(lines))


def texts(obj, out):
    if isinstance(obj, dict):
        role = obj.get("role")
        c = obj.get("content")
        if isinstance(role, str) and isinstance(c, str):
            out.append((role, c))
        elif isinstance(role, str) and isinstance(c, list):
            buf = []
            for x in c:
                if isinstance(x, dict):
                    buf.append(x.get("text") or "")
                elif isinstance(x, str):
                    buf.append(x)
            if any(buf):
                out.append((role, "".join(buf)))
        for v in obj.values():
            texts(v, out)
    elif isinstance(obj, list):
        for v in obj:
            texts(v, out)


out = []
for line in lines:
    try:
        texts(json.loads(line), out)
    except Exception:
        continue
print("messages:", len(out))
for role, body in out[-4:]:
    print(f"--- {role} ({len(body)} chars)")
    print(body[:400].replace("\n", " "))
    print("   ...tail:", body[-160:].replace("\n", " "))
