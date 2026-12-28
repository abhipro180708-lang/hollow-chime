#!/usr/bin/env python3
"""Publishes ApexRay 1.0.1 (26.2, 26.3) and Echo Compass 1.0.1 (26.4-26.4.1) to CurseForge & Modrinth."""
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

UA = "apex-abhi/batch-ports/1.0.1 (github-actions)"

TARGETS = [
    {
        "title": "ApexRay",
        "jar": "dist-batch/apexray-1.0.1+mc26.2.jar",
        "version_number": "1.0.1+mc26.2",
        "display_name": "ApexRay 1.0.1 — Night Vision Fix (Fabric 26.2)",
        "mc_versions": ["26.2"],
        "modrinth_id": "vtpTea8P",
        "curseforge_id": "1772796",
        "env": ["Client"],
        "changelog": "### ApexRay 1.0.1 — Fabric 26.2 (Java 25)\nIncludes the rebuilt 4-layer Built-In Night Vision / Fullbright fix + clean Actionbar notifications.",
    },
    {
        "title": "ApexRay",
        "jar": "dist-batch/apexray-1.0.1+mc26.3.jar",
        "version_number": "1.0.1+mc26.3",
        "display_name": "ApexRay 1.0.1 — Night Vision Fix (Fabric 26.3)",
        "mc_versions": ["26.3"],
        "modrinth_id": "vtpTea8P",
        "curseforge_id": "1772796",
        "env": ["Client"],
        "changelog": "### ApexRay 1.0.1 — Fabric 26.3 (Java 25)\nIncludes the rebuilt 4-layer Built-In Night Vision / Fullbright fix + clean Actionbar notifications.",
    },
    {
        "title": "Echo Compass",
        "jar": "dist-batch/echocompass-1.0.1+mc26.4.1.jar",
        "version_number": "1.0.1+mc26.4.1",
        "display_name": "Echo Compass 1.0.1 (Fabric 26.4–26.4.1)",
        "mc_versions": ["26.4", "26.4.1"],
        "modrinth_id": "UBgFWSJf",
        "curseforge_id": "1910956",
        "env": ["Client", "Server"],
        "changelog": "### Echo Compass 1.0.1 — Fabric 26.4–26.4.1 (Java 25)\nPorted to latest Minecraft 26.4–26.4.1 using `BlockSoundSets`, `SavedDataType` + Codec, and 26.x items/recipes.",
    },
]


def enc(fields, files):
    b = f"----Batch{uuid.uuid4().hex}"
    out = bytearray()
    for k, v in fields:
        out.extend(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    for k, fn, data, ct in files:
        ct = ct or mimetypes.guess_type(fn)[0] or "application/octet-stream"
        out.extend(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{fn}\"\r\nContent-Type: {ct}\r\n\r\n".encode())
        out.extend(data)
        out.extend(b"\r\n")
    out.extend(f"--{b}--\r\n".encode())
    return bytes(out), f"multipart/form-data; boundary={b}"


def req(url, method="GET", headers=None, data=None):
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(r, timeout=90) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} {url}: {e.read().decode('utf-8', errors='replace')}") from e


def main():
    cf = os.environ.get("CURSEFORGE_TOKEN", "").strip()
    mr = os.environ.get("MODRINTH_TOKEN", "").strip()
    cf_h = {"X-Api-Token": cf, "User-Agent": UA}
    mr_h = {"Authorization": mr, "User-Agent": UA}

    _, tr = req("https://minecraft.curseforge.com/api/game/version-types", headers=cf_h)
    vtypes = json.loads(tr)
    _, vr = req("https://minecraft.curseforge.com/api/game/versions", headers=cf_h)
    allv = json.loads(vr)
    mc_t = {t["id"] for t in vtypes if str(t.get("slug", "")).startswith("minecraft")}
    ld_t = {t["id"] for t in vtypes if t.get("slug") == "modloader"}
    jv_t = {t["id"] for t in vtypes if t.get("slug") == "java"}
    en_t = {t["id"] for t in vtypes if t.get("slug") == "environment"}

    existing_mr = {}
    for pid in {x["modrinth_id"] for x in TARGETS}:
        _, raw = req(f"https://api.modrinth.com/v2/project/{pid}/version", headers=mr_h)
        existing_mr[pid] = {v["version_number"]: v["id"] for v in json.loads(raw)}

    for t in TARGETS:
        if not os.path.isfile(t["jar"]):
            print(f"[SKIP] Missing JAR: {t['jar']}")
            continue
        jb = open(t["jar"], "rb").read()
        ids, matched_mc = [], []
        for e in allv:
            n, tid = e.get("name"), e.get("gameVersionTypeID")
            if n in t["mc_versions"] and tid in mc_t:
                ids.append(e["id"]); matched_mc.append((n, e["id"]))
            elif n == "Fabric" and tid in ld_t:
                ids.append(e["id"])
            elif n == "Java 25" and tid in jv_t:
                ids.append(e["id"])
            elif n in t["env"] and tid in en_t:
                ids.append(e["id"])
        ids = sorted(set(ids))
        print(f"[CurseForge] {t['display_name']} -> MC={matched_mc}, IDs={ids}")
        if matched_mc:
            meta = {
                "changelog": t["changelog"],
                "changelogType": "markdown",
                "displayName": t["display_name"],
                "gameVersions": ids,
                "releaseType": "release",
                "relations": {"projects": [{"slug": "fabric-api", "type": "requiredDependency"}]},
            }
            body, ct = enc([("metadata", json.dumps(meta))], [("file", os.path.basename(t["jar"]), jb, "application/java-archive")])
            _, rr = req(f"https://minecraft.curseforge.com/api/projects/{t['curseforge_id']}/upload-file", method="POST",
                        headers={"X-Api-Token": cf, "Content-Type": ct, "User-Agent": UA}, data=body)
            print(f"[CurseForge] Uploaded {t['display_name']} -> File ID: {json.loads(rr).get('id')}")

        pid, vn = t["modrinth_id"], t["version_number"]
        if vn in existing_mr[pid]:
            print(f"[Modrinth] Already exists: {t['display_name']} ({existing_mr[pid][vn]})")
        else:
            vd = {
                "name": t["display_name"],
                "version_number": vn,
                "changelog": t["changelog"],
                "dependencies": [{"project_id": "P7dR8mSH", "dependency_type": "required"}],
                "game_versions": t["mc_versions"],
                "version_type": "release",
                "loaders": ["fabric"],
                "featured": True,
                "project_id": pid,
                "file_parts": ["file"],
                "primary_file": "file",
            }
            body, ct = enc([("data", json.dumps(vd))], [("file", os.path.basename(t["jar"]), jb, "application/java-archive")])
            rh = dict(mr_h); rh["Content-Type"] = ct
            _, vrsp = req("https://api.modrinth.com/v2/version", method="POST", headers=rh, data=body)
            print(f"[Modrinth] Uploaded {t['display_name']} -> Version ID: {json.loads(vrsp).get('id')}")

    ph = dict(mr_h); ph["Content-Type"] = "application/json"
    for pid in {x["modrinth_id"] for x in TARGETS}:
        code, _ = req(f"https://api.modrinth.com/v3/project/{pid}/disclosures", method="PATCH", headers=ph,
                      data=json.dumps({"set": [{"type": "ai_content", "uses": ["code", "assets", "text"]}], "remove": []}).encode())
        print(f"[Modrinth] AI disclosure confirmed for {pid}: HTTP {code}")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print(f"ERROR: {ex}", file=sys.stderr)
        sys.exit(1)
