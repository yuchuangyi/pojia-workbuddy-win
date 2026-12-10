#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""清理"非当前人格目录"和已不存在文件的封条记录；当前启用的靶点不受影响。"""
import json
import pathlib

seal_path = pathlib.Path("seal.json")
seal = json.loads(seal_path.read_text("utf-8"))
files = seal.get("files", {})
active = seal.get("persona_dir") or ""

drop = []
for key in list(files):
    p = pathlib.Path(key)
    if not p.exists():
        drop.append(key)
        continue
    if "user-" in key and "-personal" in key and active and active not in key:
        drop.append(key)

for key in drop:
    files.pop(key)
seal_path.write_text(json.dumps(seal, ensure_ascii=False, indent=2), "utf-8")
print(f"清理 {len(drop)} 条（非当前人格目录 / 已不存在），剩余 {len(files)} 条")
for key in drop[:5]:
    print("  -", key)
