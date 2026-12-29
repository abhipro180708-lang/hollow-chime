#!/usr/bin/env python3
"""
Checks Fabric Meta + Fabric API daily for any NEW stable Minecraft version (26.x+).
For each missing version across ALL 5 existing mods:
  - Echo Compass (UBgFWSJf / CF 1910956)
  - Hollow Chime (MvIW1YQJ / CF 1910865)
  - ApexRay      (vtpTea8P / CF 1772796)
  - ApexESP      (HliSB1dr / CF 1776169)
  - ApexOreEsp   (RuD6IGbK / CF 1781501)
  1. Compiles the real native mod JAR with Gradle + Fabric Loom 1.20.2.
  2. Audits fabric.mod.json and all bundled JSONs.
  3. Publishes ONLY passing builds to Modrinth & CurseForge (keeps AI disclosures ON).
  4. Reports any API-breaking future versions via exit summary / GitHub Issue without uploading broken JARs.
"""
import json
import mimetypes
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import uuid
import zipfile

USER_AGENT = "apex-abhi/auto-mc-updater/1.1 (github-actions)"
MODS = [
    {
        "title": "Echo Compass",
        "dir": "echo-compass-264",
        "archive_prefix": "echocompass",
        "base_version": "1.0.1",
        "modrinth_id": "UBgFWSJf",
        "curseforge_id": "1910956",
        "cf_env": ("Client", "Server"),
    },
    {
        "title": "Hollow Chime",
        "dir": "hollow-chime-264",
        "archive_prefix": "hollowchime",
        "base_version": "1.0.1",
        "modrinth_id": "MvIW1YQJ",
        "curseforge_id": "1910865",
        "cf_env": ("Client", "Server"),
    },
    {
        "title": "ApexRay",
        "dir": "apexray-264",
        "archive_prefix": "apexray",
        "base_version": "1.0.1",
        "modrinth_id": "vtpTea8P",
        "curseforge_id": "1772796",
        "cf_env": ("Client",),
    },
    {
        "title": "ApexESP",
        "dir": "apexesp-264",
        "archive_prefix": "apexesp",
        "base_version": "1.0.1",
        "modrinth_id": "HliSB1dr",
        "curseforge_id": "1776169",
        "cf_env": ("Client",),
    },
    {
        "title": "ApexOreEsp",
        "dir": "apexoreesp-264",
        "archive_prefix": "apexoreesp",
        "base_version": "1.0.1",
        "modrinth_id": "RuD6IGbK",
        "curseforge_id": "1781501",
        "cf_env": ("Client",),
    },
]


def http_req(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {"User-Agent": USER_AGENT}, method=method)
    with urllib.request.urlopen(req, timeout=90) as resp:
        return resp.status, resp.read().decode("utf-8", errors="replace")


def encode_multipart(fields, files):
    boundary = f"----AutoMC{uuid.uuid4().hex}"
    body = bytearray()
    for name, value in fields:
        body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode("utf-8"))
    for name, filename, data, ctype in files:
        ctype = ctype or mimetypes.guess_type(filename)[0] or "application/octet-stream"
        body.extend(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"; filename=\"{filename}\"\r\nContent-Type: {ctype}\r\n\r\n".encode("utf-8"))
        body.extend(data)
        body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode("utf-8"))
    return bytes(body), f"multipart/form-data; boundary={boundary}"


def mc_dep_range(mc_ver):
    parts = mc_ver.split(".")
    if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
        major, minor = int(parts[0]), int(parts[1])
        return f">={major}.{minor} <{major}.{minor + 1}"
    return f"~{mc_ver}"


def audit_jar(jar_path):
    with zipfile.ZipFile(jar_path) as z:
        for n in z.namelist():
            if n.endswith(".json"):
                json.loads(z.read(n))
        fm = json.loads(z.read("fabric.mod.json"))
        assert fm.get("id") and fm.get("version")


def get_latest_stable_mc_and_fapi(limit=6):
    _, raw_meta = http_req("https://meta.fabricmc.net/v2/versions/game")
    stables = [x["version"] for x in json.loads(raw_meta) if x.get("stable")][:limit]
    # Keep only 26.x+ unobfuscated Java 25 line
    stables = [v for v in stables if re.match(r"^(2[6-9]|[3-9]\d)\.", v)]

    _, raw_fapi = http_req("https://api.modrinth.com/v2/project/fabric-api/version")
    fapi_list = json.loads(raw_fapi)

    targets = {}
    for v in stables:
        for item in fapi_list:
            ver_num = item.get("version_number", "")
            if any(tag in ver_num for tag in ("snapshot", "pre", "rc")):
                continue
            if "fabric" in item.get("loaders", []) and v in item.get("game_versions", []):
                # Deduplicate by the primary build version (fapi version_number)
                if ver_num not in targets:
                    gv = sorted(x for x in item["game_versions"] if re.match(r"^(2[6-9]|[3-9]\d)\.", x))
                    targets[ver_num] = {"mc_version": gv[-1], "mc_versions": gv, "fapi_version": ver_num}
                break
    return list(targets.values())


def main():
    mr_token = os.environ.get("MODRINTH_TOKEN", "").strip()
    cf_token = os.environ.get("CURSEFORGE_TOKEN", "").strip()
    if not mr_token or not cf_token:
        print("Missing MODRINTH_TOKEN or CURSEFORGE_TOKEN.")
        sys.exit(1)

    mr_hdrs = {"Authorization": mr_token, "User-Agent": USER_AGENT}
    cf_hdrs = {"X-Api-Token": cf_token, "User-Agent": USER_AGENT}

    targets = get_latest_stable_mc_and_fapi(limit=8)
    print(f"Latest stable 26.x+ targets: {targets}")

    _, types_raw = http_req("https://minecraft.curseforge.com/api/game/version-types", headers=cf_hdrs)
    version_types = json.loads(types_raw)
    _, vers_raw = http_req("https://minecraft.curseforge.com/api/game/versions", headers=cf_hdrs)
    all_cf_versions = json.loads(vers_raw)

    mc_type_ids = {t["id"] for t in version_types if str(t.get("slug", "")).startswith("minecraft")}
    loader_type_ids = {t["id"] for t in version_types if t.get("slug") == "modloader"}
    java_type_ids = {t["id"] for t in version_types if t.get("slug") == "java"}
    env_type_ids = {t["id"] for t in version_types if t.get("slug") == "environment"}

    failures = []
    uploaded = []

    for mod in MODS:
        # Check project review status on Modrinth
        try:
            _, praw = http_req(f"https://api.modrinth.com/v2/project/{mod['modrinth_id']}", headers=mr_hdrs)
            pdata = json.loads(praw)
            pstatus = pdata.get("status", "unknown")
            print(f"[STATUS] {mod['title']} ({mod['modrinth_id']}): {pstatus}")
        except Exception as exc:
            print(f"[STATUS-WARN] {mod['title']}: {exc}")

        _, raw_vers = http_req(f"https://api.modrinth.com/v2/project/{mod['modrinth_id']}/version", headers=mr_hdrs)
        covered_mc = set()
        for v in json.loads(raw_vers):
            covered_mc.update(v.get("game_versions", []))

        for t in targets:
            mc_ver = t["mc_version"]
            gv = t["mc_versions"]
            if all(ver in covered_mc for ver in gv):
                print(f"[UP-TO-DATE] {mod['title']} already covers {gv}")
                continue

            mc_dep = mc_dep_range(mc_ver)
            print(f"[BUILD] {mod['title']} for {gv} (fapi={t['fapi_version']}, dep={mc_dep})...")
            libs_dir = os.path.join(mod["dir"], "build", "libs")
            if os.path.isdir(libs_dir):
                for fn in os.listdir(libs_dir):
                    os.remove(os.path.join(libs_dir, fn))

            res = subprocess.run(
                [
                    "gradle", "build", "--no-daemon",
                    f"-Pmc_version={mc_ver}",
                    f"-Pfapi_version={t['fapi_version']}",
                    f"-Pmc_dep={mc_dep}",
                ],
                cwd=mod["dir"],
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                msg = f"{mod['title']} failed to compile for MC {mc_ver} ({t['fapi_version']}). Manual port needed."
                print(f"[FAIL] {msg}\n{res.stderr[-1200:]}")
                failures.append(msg)
                continue

            jars = [f for f in os.listdir(libs_dir) if f.endswith(".jar") and not f.endswith("-sources.jar")]
            if not jars:
                failures.append(f"{mod['title']} produced no JAR for MC {mc_ver}")
                continue
            jar_path = os.path.join(libs_dir, jars[0])
            audit_jar(jar_path)
            with open(jar_path, "rb") as f:
                jar_bytes = f.read()

            ver_num = f"{mod['base_version']}+mc{mc_ver}"
            range_lbl = gv[0] if len(gv) == 1 else f"{gv[0]}–{gv[-1]}"
            display = f"{mod['title']} {mod['base_version']} (Fabric {range_lbl})"
            changelog = f"### {display}\nAuto-built & verified for Minecraft {range_lbl} (Fabric API `{t['fapi_version']}`, Java 25)."

            # Upload Modrinth
            v_data = {
                "name": display,
                "version_number": ver_num,
                "changelog": changelog,
                "dependencies": [{"project_id": "P7dR8mSH", "dependency_type": "required"}],
                "game_versions": gv,
                "version_type": "release",
                "loaders": ["fabric"],
                "featured": True,
                "project_id": mod["modrinth_id"],
                "file_parts": ["file"],
                "primary_file": "file",
            }
            body, ctype = encode_multipart([("data", json.dumps(v_data))], [("file", os.path.basename(jar_path), jar_bytes, "application/java-archive")])
            req_h = dict(mr_hdrs)
            req_h["Content-Type"] = ctype
            _, mr_resp = http_req("https://api.modrinth.com/v2/version", method="POST", headers=req_h, data=body)
            print(f"[Modrinth] Uploaded {display} -> {json.loads(mr_resp).get('id')}")

            # Keep AI disclosure ON
            patch_h = dict(mr_hdrs)
            patch_h["Content-Type"] = "application/json"
            http_req(
                f"https://api.modrinth.com/v3/project/{mod['modrinth_id']}/disclosures",
                method="PATCH",
                headers=patch_h,
                data=json.dumps({"set": [{"type": "ai_content", "uses": ["code", "assets", "text"]}], "remove": []}).encode("utf-8"),
            )

            # Upload CurseForge
            cf_ids = []
            allowed_env = mod.get("cf_env", ("Client", "Server"))
            for e in all_cf_versions:
                name, tid = e.get("name"), e.get("gameVersionTypeID")
                if name in gv and tid in mc_type_ids:
                    cf_ids.append(e["id"])
                elif name == "Fabric" and tid in loader_type_ids:
                    cf_ids.append(e["id"])
                elif name == "Java 25" and tid in java_type_ids:
                    cf_ids.append(e["id"])
                elif name in allowed_env and tid in env_type_ids:
                    cf_ids.append(e["id"])
            if cf_ids:
                meta = {
                    "changelog": changelog,
                    "changelogType": "markdown",
                    "displayName": display,
                    "gameVersions": sorted(set(cf_ids)),
                    "releaseType": "release",
                    "relations": {"projects": [{"slug": "fabric-api", "type": "requiredDependency"}]},
                }
                cb, cct = encode_multipart([("metadata", json.dumps(meta))], [("file", os.path.basename(jar_path), jar_bytes, "application/java-archive")])
                _, cf_resp = http_req(
                    f"https://minecraft.curseforge.com/api/projects/{mod['curseforge_id']}/upload-file",
                    method="POST",
                    headers={"X-Api-Token": cf_token, "Content-Type": cct, "User-Agent": USER_AGENT},
                    data=cb,
                )
                print(f"[CurseForge] Uploaded {display} -> {json.loads(cf_resp).get('id')}")
            uploaded.append(display)

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY", "")
    lines = ["## Auto MC Version Updater Summary"]
    lines.append(f"- Uploaded: {len(uploaded)}")
    for u in uploaded:
        lines.append(f"  - ✅ {u}")
    if failures:
        lines.append(f"- Needs manual port ({len(failures)}):")
        for fmsg in failures:
            lines.append(f"  - ⚠️ {fmsg}")
    if summary_path:
        with open(summary_path, "a") as sf:
            sf.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    if failures:
        sys.exit(2)


if __name__ == "__main__":
    main()
