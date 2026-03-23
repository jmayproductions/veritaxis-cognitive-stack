from __future__ import annotations
import hashlib, json, time
def hash_line(line: dict) -> str:
    stable = {k:v for k,v in line.items() if k not in ('overrides','audit','ts')}
    return hashlib.sha256(json.dumps(stable, sort_keys=True).encode('utf-8')).hexdigest()
def record_change(changelog: list, field: str, old, new, user: str):
    changelog.append({"field":field,"old":old,"new":new,"user":user,"ts":int(time.time())})
