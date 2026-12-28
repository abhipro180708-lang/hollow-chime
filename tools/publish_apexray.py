#!/usr/bin/env python3
"""
Automated CurseForge & Modrinth publisher for ApexRay v1.0.1 (Night Vision Fix).
Uses CURSEFORGE_TOKEN and MODRINTH_TOKEN from GitHub Actions Secrets.
"""
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

USER_AGENT = "apex-abhi/apexray/1.0.1 (github-actions-publisher)"
JAR_PATH = os.environ.get("APEXRAY_JAR", "apexray-v101/build/libs/apexray-1.0.1.jar")
CURSEFORGE_PROJECT_ID = os.environ.get("APEXRAY_CURSEFORGE_ID", "1772796").strip()
MODRINTH_PROJECT_ID = os.environ.get("APEXRAY_MODRINTH_ID", "vtpTea8P").strip()
MC_VERSIONS = ["26.1", "26.1.1", "26.1.2"]
MOD_VERSION = "1.0.1"
DISPLAY_NAME = "ApexRay 1.0.1 — Night Vision Fix (Fabric 26.1–26.1.2)"

CHANGELOG_MD = """### ApexRay 1.0.1 — Built-In Night Vision / Fullbright Fix
Thanks for reporting the Night Vision issue!

#### Fixed
- **Rebuilt Built-In Night Vision / Fullbright** directly at the Minecraft 26.1.2 lightmap & renderer level (`LightmapRenderStateExtractor`, `GameRenderer.getNightVisionScale`, `OptionInstance` gamma override, and virtual client-side `MobEffects.NIGHT_VISION` state) so it stays reliably bright in caves, Nether, End, after respawns, and across dimension changes — without needing a real potion or modifying `options.txt`.
- **No longer deletes real Night Vision potions** when toggling ApexRay OFF.
- **No stuck brightness** when turning ApexRay OFF (lightmap immediately refreshes).
- **Clean Actionbar notifications** (`ApexRay » ON (Night Vision + Fullbright)` / `OFF`) instead of chat spam.
- Added missing `en_us.json` translation for the `Toggle ApexRay` keybind (`B`).
- Updated `fabric.mod.json` with accurate requirements (`Minecraft >=26.1 <26.2`, `Java >=25`, `environment: client`).

#### Preserved
- All 32 original whitelisted ore/storage/hazard blocks.
- Original `B` toggle keybind and optional Sodium compatibility (`LevelSlice` mixin).
"""


def encode_multipart(fields, files):
    boundary = f"----ApexRay{uuid.uuid4().hex}"
    body = bytearray()
    for name, value in fields:
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
        body.extend(str(value).encode("utf-8"))
        body.extend(b"\r\n")
    for name, filename, data, ctype in files:
        if not ctype:
            ctype = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode("utf-8"))
        body.extend(f"Content-Type: {ctype}\r\n\r\n".encode("utf-8"))
        body.extend(data)
        body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode("utf-8"))
    return bytes(body), f"multipart/form-data; boundary={boundary}"


def http_request(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from {url}: {raw}") from e


def publish_curseforge():
    token = os.environ.get("CURSEFORGE_TOKEN", "").strip()
    if not token:
        print("[CurseForge] CURSEFORGE_TOKEN missing — skipping.")
        return

    hdrs = {"X-Api-Token": token, "User-Agent": USER_AGENT}
    _, types_raw = http_request("https://minecraft.curseforge.com/api/game/version-types", headers=hdrs)
    version_types = json.loads(types_raw)
    _, vers_raw = http_request("https://minecraft.curseforge.com/api/game/versions", headers=hdrs)
    all_versions = json.loads(vers_raw)

    type_slug_by_id = {t["id"]: str(t.get("slug", "")) for t in version_types}
    mc_type_ids = {t["id"] for t in version_types if str(t.get("slug", "")).startswith("minecraft")}
    loader_type_ids = {t["id"] for t in version_types if t.get("slug") == "modloader"}
    java_type_ids = {t["id"] for t in version_types if t.get("slug") == "java"}
    env_type_ids = {t["id"] for t in version_types if t.get("slug") == "environment"}

    matched_mc = []
    matched_other = []
    ids = []
    for entry in all_versions:
        name = entry.get("name")
        t_id = entry.get("gameVersionTypeID")
        if name in MC_VERSIONS and t_id in mc_type_ids:
            ids.append(entry["id"])
            matched_mc.append((name, entry["id"], type_slug_by_id.get(t_id, "")))
        elif name == "Fabric" and t_id in loader_type_ids:
            ids.append(entry["id"])
            matched_other.append((name, entry["id"], "modloader"))
        elif name == "Java 25" and t_id in java_type_ids:
            ids.append(entry["id"])
            matched_other.append((name, entry["id"], "java"))
        elif name == "Client" and t_id in env_type_ids:
            ids.append(entry["id"])
            matched_other.append((name, entry["id"], "environment"))

    print(f"[CurseForge] Matched MC versions: {matched_mc}")
    print(f"[CurseForge] Matched other tags: {matched_other}")
    if not matched_mc:
        avail_26 = [
            (e.get("name"), e.get("id"), type_slug_by_id.get(e.get("gameVersionTypeID"), ""))
            for e in all_versions
            if e.get("gameVersionTypeID") in mc_type_ids and str(e.get("name", "")).startswith("26")
        ]
        raise RuntimeError(f"No MC 26.1.x versions matched on CurseForge! Available 26.x: {avail_26[:30]}")

    ids = sorted(set(ids))
    with open(JAR_PATH, "rb") as f:
        jar_bytes = f.read()

    metadata = {
        "changelog": CHANGELOG_MD,
        "changelogType": "markdown",
        "displayName": DISPLAY_NAME,
        "gameVersions": ids,
        "releaseType": "release",
        "relations": {"projects": [{"slug": "fabric-api", "type": "requiredDependency"}]},
    }
    body_bytes, content_type = encode_multipart(
        fields=[("metadata", json.dumps(metadata))],
        files=[("file", os.path.basename(JAR_PATH), jar_bytes, "application/java-archive")],
    )
    _, resp_raw = http_request(
        f"https://minecraft.curseforge.com/api/projects/{CURSEFORGE_PROJECT_ID}/upload-file",
        method="POST",
        headers={"X-Api-Token": token, "Content-Type": content_type, "User-Agent": USER_AGENT},
        data=body_bytes,
    )
    resp_json = json.loads(resp_raw)
    print(f"[CurseForge] Uploaded ApexRay {MOD_VERSION} to project {CURSEFORGE_PROJECT_ID}! File ID: {resp_json.get('id')}")


def publish_modrinth():
    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token:
        print("[Modrinth] MODRINTH_TOKEN missing — skipping.")
        return

    headers = {"Authorization": token, "User-Agent": USER_AGENT}
    _, existing_raw = http_request(
        f"https://api.modrinth.com/v2/project/{MODRINTH_PROJECT_ID}/version",
        headers=headers,
    )
    existing = json.loads(existing_raw)
    existing_nums = {v.get("version_number"): v.get("id") for v in existing}

    if MOD_VERSION in existing_nums:
        print(f"[Modrinth] Version {MOD_VERSION} already exists -> ID: {existing_nums[MOD_VERSION]} — skipping upload.")
    else:
        with open(JAR_PATH, "rb") as f:
            jar_bytes = f.read()
        version_data = {
            "name": DISPLAY_NAME,
            "version_number": MOD_VERSION,
            "changelog": CHANGELOG_MD,
            "dependencies": [{"project_id": "P7dR8mSH", "dependency_type": "required"}],
            "game_versions": MC_VERSIONS,
            "version_type": "release",
            "loaders": ["fabric"],
            "featured": True,
            "project_id": MODRINTH_PROJECT_ID,
            "file_parts": ["file"],
            "primary_file": "file",
        }
        body_bytes, content_type = encode_multipart(
            fields=[("data", json.dumps(version_data))],
            files=[("file", os.path.basename(JAR_PATH), jar_bytes, "application/java-archive")],
        )
        req_headers = dict(headers)
        req_headers["Content-Type"] = content_type
        _, v_resp = http_request(
            "https://api.modrinth.com/v2/version",
            method="POST",
            headers=req_headers,
            data=body_bytes,
        )
        v_json = json.loads(v_resp)
        print(f"[Modrinth] Uploaded ApexRay {MOD_VERSION} -> Version ID: {v_json.get('id')}")

    # Ensure honest v3 AI disclosure remains set
    patch_headers = dict(headers)
    patch_headers["Content-Type"] = "application/json"
    code, _ = http_request(
        f"https://api.modrinth.com/v3/project/{MODRINTH_PROJECT_ID}/disclosures",
        method="PATCH",
        headers=patch_headers,
        data=json.dumps({
            "set": [{"type": "ai_content", "uses": ["code", "assets", "text"]}],
            "remove": [],
        }).encode("utf-8"),
    )
    print(f"[Modrinth] AI disclosure confirmed (HTTP {code}).")

    _, proj_raw = http_request(f"https://api.modrinth.com/v2/project/{MODRINTH_PROJECT_ID}", headers=headers)
    proj = json.loads(proj_raw)
    print(
        f"[Modrinth] Project {MODRINTH_PROJECT_ID} | status: {proj.get('status')} "
        f"| requested_status: {proj.get('requested_status')} | environment: {proj.get('environment')}"
    )


def main():
    if not os.path.isfile(JAR_PATH):
        raise RuntimeError(f"Built JAR not found at: {JAR_PATH}")
    print(f"Publishing {JAR_PATH} ({os.path.getsize(JAR_PATH)} bytes)...")
    publish_curseforge()
    publish_modrinth()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
