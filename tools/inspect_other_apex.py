#!/usr/bin/env python3
"""Read-only inspector: downloads ApexOreEsp (RuD6IGbK) and ApexESP (HliSB1dr) JARs via Modrinth API."""
import json
import os
import urllib.request

UA = "apex-abhi/inspect-apex/1.0"
TOKEN = os.environ.get("MODRINTH_TOKEN", "").strip()
HDRS = {"Authorization": TOKEN, "User-Agent": UA}
OUT = "apex-jars"
os.makedirs(OUT, exist_ok=True)

for label, pid in [("apexoreesp", "RuD6IGbK"), ("apexesp", "HliSB1dr")]:
    req = urllib.request.Request(f"https://api.modrinth.com/v2/project/{pid}/version", headers=HDRS)
    with urllib.request.urlopen(req, timeout=60) as r:
        versions = json.loads(r.read().decode("utf-8"))
    print(f"=== {label} ({pid}) -> {len(versions)} versions ===")
    for v in versions:
        files = [(f.get("filename"), f.get("url")) for f in v.get("files", [])]
        print(" ", v.get("id"), v.get("version_number"), v.get("game_versions"), files)
        for fn, url in files:
            if url and fn.endswith(".jar"):
                dest = os.path.join(OUT, f"{label}__{fn}")
                req_f = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req_f, timeout=60) as rf, open(dest, "wb") as out_f:
                    out_f.write(rf.read())
                print(f"    -> saved {dest} ({os.path.getsize(dest)} bytes)")
