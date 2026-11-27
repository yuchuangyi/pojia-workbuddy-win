#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""清理封条里已经不存在（被升级删掉）的旧靶点记录。"""
import json
import pathlib

p = pathlib.Path("seal.json")
seal = json.loads(p.read_text("utf-8"))
files = seal.get("files", {})
gone = [k for k in files if not pathlib.Path(k).exists()]
for k in gone:
    files.pop(k)
p.write_text(json.dumps(seal, ensure_ascii=False, indent=2), "utf-8")
print(f"清理 {len(gone)} 条失效记录，剩余 {len(files)} 条")
for k in gone:
    print("  -", pathlib.Path(k).parent.name, "/", pathlib.Path(k).name)
