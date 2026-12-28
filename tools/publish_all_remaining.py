#!/usr/bin/env python3
"""Publishes all remaining MC 26.x builds for ApexRay, Hollow Chime 26.4.1, ApexESP, and ApexOreEsp."""
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

UA = "apex-abhi/all-5-mods-updater/1.0.1 (github-actions)"

TARGETS = [
    # ApexRay (CF 1772796 / MR vtpTea8P) — 26.1.2 already uploaded
    ("ApexRay", "dist-all/apexray-1.0.1+mc26.2.jar", "1.0.1+mc26.2", "ApexRay 1.0.1 — Night Vision Fix (Fabric 26.2)", ["26.2"], "vtpTea8P", "1772796", ["Client"]),
    ("ApexRay", "dist-all/apexray-1.0.1+mc26.3.jar", "1.0.1+mc26.3", "ApexRay 1.0.1 — Night Vision Fix (Fabric 26.3)", ["26.3"], "vtpTea8P", "1772796", ["Client"]),
    ("ApexRay", "dist-all/apexray-1.0.1+mc26.4.1.jar", "1.0.1+mc26.4.1", "ApexRay 1.0.1 — Night Vision Fix (Fabric 26.4–26.4.1)", ["26.4", "26.4.1"], "vtpTea8P", "1772796", ["Client"]),
    # Hollow Chime (CF 1910865 / MR MvIW1YQJ) — 1.20.1..26.3 already uploaded
    ("Hollow Chime", "dist-all/hollowchime-1.0.1+mc26.4.1.jar", "1.0.1+mc26.4.1", "Hollow Chime 1.0.1 (Fabric 26.4–26.4.1)", ["26.4", "26.4.1"], "MvIW1YQJ", "1910865", ["Client", "Server"]),
    # ApexESP (CF 1776169 / MR HliSB1dr)
    ("ApexESP", "dist-all/apexesp-1.0.1+mc26.1.2.jar", "1.0.1+mc26.1.2", "ApexESP 1.0.1 (Fabric 26.1–26.1.2)", ["26.1", "26.1.1", "26.1.2"], "HliSB1dr", "1776169", ["Client"]),
    ("ApexESP", "dist-all/apexesp-1.0.1+mc26.2.jar", "1.0.1+mc26.2", "ApexESP 1.0.1 (Fabric 26.2)", ["26.2"], "HliSB1dr", "1776169", ["Client"]),
    ("ApexESP", "dist-all/apexesp-1.0.1+mc26.3.jar", "1.0.1+mc26.3", "ApexESP 1.0.1 (Fabric 26.3)", ["26.3"], "HliSB1dr", "1776169", ["Client"]),
    ("ApexESP", "dist-all/apexesp-1.0.1+mc26.4.1.jar", "1.0.1+mc26.4.1", "ApexESP 1.0.1 (Fabric 26.4–26.4.1)", ["26.4", "26.4.1"], "HliSB1dr", "1776169", ["Client"]),
    # ApexOreEsp (CF 1781501 / MR RuD6IGbK)
    ("ApexOreEsp", "dist-all/apexoreesp-1.0.1+mc26.1.2.jar", "1.0.1+mc26.1.2", "ApexOreEsp 1.0.1 (Fabric 26.1–26.1.2)", ["26.1", "26.1.1", "26.1.2"], "RuD6IGbK", "1781501", ["Client"]),
    ("ApexOreEsp", "dist-all/apexoreesp-1.0.1+mc26.2.jar", "1.0.1+mc26.2", "ApexOreEsp 1.0.1 (Fabric 26.2)", ["26.2"], "RuD6IGbK", "1781501", ["Client"]),
    ("ApexOreEsp", "dist-all/apexoreesp-1.0.1+mc26.3.jar", "1.0.1+mc26.3", "ApexOreEsp 1.0.1 (Fabric 26.3)", ["26.3"], "RuD6IGbK", "1781501", ["Client"]),
    ("ApexOreEsp", "dist-all/apexoreesp-1.0.1+mc26.4.1.jar", "1.0.1+mc26.4.1", "ApexOreEsp 1.0.1 (Fabric 26.4–26.4.1)", ["26.4", "26.4.1"], "RuD6IGbK", "1781501", ["Client"]),
]


def enc(fields, files):
    b = f"----All5{uuid.uuid4().hex}"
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
    for pid in {x[5] for x in TARGETS}:
        _, raw = req(f"https://api.modrinth.com/v2/project/{pid}/version", headers=mr_h)
        existing_mr[pid] = {v["version_number"]: v["id"] for v in json.loads(raw)}

    for title, jar, vnum, display, mcs, mr_id, cf_id, env in TARGETS:
        if not os.path.isfile(jar):
            print(f"[SKIP] Missing JAR: {jar}")
            continue
        jb = open(jar, "rb").read()
        changelog = f"### {display}\nUpdated natively for Minecraft {', '.join(mcs)} (Java 25, Fabric). Fixed honest metadata & keybind labels."
        if title == "ApexRay":
            changelog += " Includes rebuilt 4-layer Built-In Night Vision / Fullbright fix."

        ids, matched_mc = [], []
        for e in allv:
            n, tid = e.get("name"), e.get("gameVersionTypeID")
            if n in mcs and tid in mc_t:
                ids.append(e["id"]); matched_mc.append((n, e["id"]))
            elif n == "Fabric" and tid in ld_t:
                ids.append(e["id"])
            elif n == "Java 25" and tid in jv_t:
                ids.append(e["id"])
            elif n in env and tid in en_t:
                ids.append(e["id"])
        ids = sorted(set(ids))
        if matched_mc:
            meta = {
                "changelog": changelog,
                "changelogType": "markdown",
                "displayName": display,
                "gameVersions": ids,
                "releaseType": "release",
                "relations": {"projects": [{"slug": "fabric-api", "type": "requiredDependency"}]},
            }
            body, ct = enc([("metadata", json.dumps(meta))], [("file", os.path.basename(jar), jb, "application/java-archive")])
            _, rr = req(f"https://minecraft.curseforge.com/api/projects/{cf_id}/upload-file", method="POST",
                        headers={"X-Api-Token": cf, "Content-Type": ct, "User-Agent": UA}, data=body)
            print(f"[CF] {display} -> File ID: {json.loads(rr).get('id')} (MC={matched_mc})")
        else:
            print(f"[CF-SKIP] {display}: no matching MC version IDs")

        if vnum in existing_mr[mr_id]:
            print(f"[MR-SKIP] {display} already exists ({existing_mr[mr_id][vnum]})")
        else:
            vd = {
                "name": display,
                "version_number": vnum,
                "changelog": changelog,
                "dependencies": [{"project_id": "P7dR8mSH", "dependency_type": "required"}],
                "game_versions": mcs,
                "version_type": "release",
                "loaders": ["fabric"],
                "featured": True,
                "project_id": mr_id,
                "file_parts": ["file"],
                "primary_file": "file",
            }
            body, ct = enc([("data", json.dumps(vd))], [("file", os.path.basename(jar), jb, "application/java-archive")])
            rh = dict(mr_h); rh["Content-Type"] = ct
            _, vrsp = req("https://api.modrinth.com/v2/version", method="POST", headers=rh, data=body)
            print(f"[MR] {display} -> Version ID: {json.loads(vrsp).get('id')}")

    ph = dict(mr_h); ph["Content-Type"] = "application/json"
    for pid in sorted({x[5] for x in TARGETS}):
        code, _ = req(f"https://api.modrinth.com/v3/project/{pid}/disclosures", method="PATCH", headers=ph,
                      data=json.dumps({"set": [{"type": "ai_content", "uses": ["code", "assets", "text"]}], "remove": []}).encode())
        print(f"[MR-DISCLOSURE] {pid}: HTTP {code}")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print(f"ERROR: {ex}", file=sys.stderr)
        sys.exit(1)
