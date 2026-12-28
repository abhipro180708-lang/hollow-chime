#!/usr/bin/env python3
"""
Automated Modrinth & CurseForge publisher for Echo Compass (by apex abhi).
Reads files from ./echo-compass/release/ and uses MODRINTH_TOKEN / CURSEFORGE_TOKEN
from GitHub Actions Secrets.
"""
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

USER_AGENT = "apex-abhi/echo-compass/1.0.0 (github-actions-publisher)"
BASE_DIR = os.environ.get("ECHO_DIR", "echo-compass")
JAR_PATH = os.path.join(BASE_DIR, "release", "echocompass-1.0.0+mc1.21.1.jar")
ICON_PATH = os.path.join(BASE_DIR, "release", "curseforge_modrinth_icon.png")

SUMMARY = (
    "A brass-amethyst acoustic compass that pings your last death, hidden mob spawners, "
    "and home anchors with sonar sound and directional particle arcs — no Netherite required."
)

BODY_MD = """# Echo Compass

**Find your way back. Hear what lies beneath.**

**Echo Compass** is a lightweight, 100% original **acoustic exploration & utility mod** for Minecraft **1.21–1.21.1 (Fabric)** by **apex abhi**. Crafted from Copper, Amethyst, Redstone, and String, it turns survival navigation into crisp sonar pings and glowing directional particle arcs — **no Netherite Lodestone required!**

---

### 3 Acoustic Ping Modes (Sneak + Right-Click to switch)

1. **Death Echo Mode**
   - Automatically records your last death spot across dimensions (persists across restarts!).
   - Right-click to fire a rising crystalline sonar ping and directional cyan particle arc showing distance, compass direction, and elevation.
   - Closer = higher, brighter pitch!
2. **Spawner Sense Mode**
   - Lightweight chunk-level scanner detects the nearest underground **Mob Spawner** within **48 blocks** — zero lag on PC or mobile!
3. **Home Anchor Mode**
   - Sneak + Right-click any **Bed**, **Campfire**, **Soul Campfire**, **Lodestone**, or the new **Anchor Chime** block to lock your personal Home Anchor without wasting Netherite.
   - Falls back to your respawn point automatically if no anchor is set!

---

### Craftable Item & Block

- **Echo Compass:** Copper Ingots + Amethyst Shards + Redstone + String
- **Anchor Chime (Block):** Copper Ingots + Amethyst Shards + Iron Ingot — right-click to bind your Home Anchor!

---

### Original Audio & Mobile Friendly

- 4 custom synthesized **copyright-free `.ogg` sonar sounds** (`sonar_ping`, `spawner_sense`, `mode_switch`, `anchor_bind`).
- Ultra-lightweight & smooth on **PC** and **Android launchers (Zalith Launcher / PojavLauncher)**.
- **MIT License** — safe for any modpack!

---

### Testing / Utility Commands

- `/echocompass status` — Show current mode, Death Echo, and Home Anchor
- `/echocompass mode <death|spawner|home>` — Switch mode
- `/echocompass setdeath` — Record current spot as a test Death Echo
- `/echocompass sethome` — Bind current spot as Home Anchor
"""

CHANGELOG_MD = """### Echo Compass 1.0.0 — Initial Release (Fabric 1.21–1.21.1)
- Added **Echo Compass** item with 3 modes: **Death Echo**, **Spawner Sense** (48m chunk-level scanner), and **Home Anchor**.
- Added **Anchor Chime** decorative waypoint block.
- Added persistent NBT world storage (`EchoState`) across deaths and restarts.
- Added 4 custom synthesized copyright-free `.ogg` sonar sound effects.
- Added `/echocompass` utility/testing commands.
"""


def encode_multipart(fields, files):
    boundary = f"----EchoCompass{uuid.uuid4().hex}"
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


def publish_modrinth():
    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token:
        print("[Modrinth] MODRINTH_TOKEN missing — skipping.")
        return
    headers = {"Authorization": token, "User-Agent": USER_AGENT}
    project_id = os.environ.get("ECHO_MODRINTH_PROJECT_ID", "").strip()

    if not project_id:
        print("[Modrinth] Creating brand-new project 'Echo Compass'...")
        with open(ICON_PATH, "rb") as f:
            icon_bytes = f.read()

        payload = {
            "slug": "echo-compass",
            "title": "Echo Compass",
            "description": SUMMARY,
            "body": BODY_MD,
            "categories": ["utility", "adventure", "equipment"],
            "additional_categories": ["transportation"],
            "client_side": "required",
            "server_side": "required",
            "project_type": "mod",
            "license_id": "MIT",
            "status": "draft",
            "is_draft": True,
            "source_url": "https://github.com/abhipro180708-lang/echo-compass",
            "issues_url": "https://github.com/abhipro180708-lang/echo-compass/issues",
            "initial_versions": [],
            "gallery_items": [],
        }
        body_bytes, content_type = encode_multipart(
            fields=[("data", json.dumps(payload))],
            files=[("icon", "icon.png", icon_bytes, "image/png")],
        )
        req_headers = dict(headers)
        req_headers["Content-Type"] = content_type
        try:
            _, resp_text = http_request(
                "https://api.modrinth.com/v2/project",
                method="POST",
                headers=req_headers,
                data=body_bytes,
            )
        except RuntimeError as e:
            if "slug" in str(e).lower() or "already taken" in str(e).lower():
                payload["slug"] = "echo-compass-apex"
                body_bytes, content_type = encode_multipart(
                    fields=[("data", json.dumps(payload))],
                    files=[("icon", "icon.png", icon_bytes, "image/png")],
                )
                req_headers["Content-Type"] = content_type
                _, resp_text = http_request(
                    "https://api.modrinth.com/v2/project",
                    method="POST",
                    headers=req_headers,
                    data=body_bytes,
                )
            else:
                raise

        project = json.loads(resp_text)
        project_id = project["id"]
        print(f"[Modrinth] Created project! ID: {project_id} | Slug: {project.get('slug')}")
    else:
        print(f"[Modrinth] Using existing Echo Compass project ID: {project_id}")

    # Check existing versions to avoid duplicates
    _, existing_raw = http_request(f"https://api.modrinth.com/v2/project/{project_id}/version", headers=headers)
    existing_nums = {v.get("version_number") for v in json.loads(existing_raw)}

    if "1.0.0+mc1.21.1" not in existing_nums:
        with open(JAR_PATH, "rb") as f:
            jar_bytes = f.read()
        version_data = {
            "name": "Echo Compass 1.0.0 (Fabric 1.21–1.21.1)",
            "version_number": "1.0.0+mc1.21.1",
            "changelog": CHANGELOG_MD,
            "dependencies": [{"project_id": "P7dR8mSH", "dependency_type": "required"}],
            "game_versions": ["1.21", "1.21.1"],
            "version_type": "release",
            "loaders": ["fabric"],
            "featured": True,
            "project_id": project_id,
            "file_parts": ["file"],
            "primary_file": "file",
        }
        body_bytes, content_type = encode_multipart(
            fields=[("data", json.dumps(version_data))],
            files=[("file", os.path.basename(JAR_PATH), jar_bytes, "application/java-archive")],
        )
        req_headers = dict(headers)
        req_headers["Content-Type"] = content_type
        _, v_resp = http_request("https://api.modrinth.com/v2/version", method="POST", headers=req_headers, data=body_bytes)
        v_json = json.loads(v_resp)
        print(f"[Modrinth] Uploaded version 1.0.0+mc1.21.1 -> ID: {v_json.get('id')}")
    else:
        print("[Modrinth] Version 1.0.0+mc1.21.1 already exists — skipping duplicate.")

    # Set required environment field and submit for review
    patch_headers = dict(headers)
    patch_headers["Content-Type"] = "application/json"
    http_request(
        f"https://api.modrinth.com/v2/project/{project_id}",
        method="PATCH",
        headers=patch_headers,
        data=json.dumps({
            "environment": ["client_and_server"],
            "client_side": "required",
            "server_side": "required",
        }).encode("utf-8"),
    )
    try:
        http_request(
            f"https://api.modrinth.com/v3/project/{project_id}/disclosures",
            method="PATCH",
            headers=patch_headers,
            data=json.dumps({
                "set": [{"type": "ai_content", "uses": ["code", "assets", "text"]}],
                "remove": [],
            }).encode("utf-8"),
        )
        print("[Modrinth] Enabled AI disclosure (code, assets, text) via v3.")
    except Exception as disc_err:
        print(f"[Modrinth] AI disclosure note: {disc_err}")
    if os.environ.get("MODRINTH_SUBMIT_REVIEW", "true").lower() == "true":
        code, _ = http_request(
            f"https://api.modrinth.com/v2/project/{project_id}",
            method="PATCH",
            headers=patch_headers,
            data=json.dumps({"status": "processing", "requested_status": "approved"}).encode("utf-8"),
        )
        print(f"[Modrinth] Submitted Echo Compass for review! HTTP {code}")

    _, check_raw = http_request(f"https://api.modrinth.com/v2/project/{project_id}", headers=headers)
    cj = json.loads(check_raw)
    print(f"[Modrinth] Project URL: https://modrinth.com/project/{project_id}")
    print(f"[Modrinth] Status: {cj.get('status')} | requested_status: {cj.get('requested_status')} | environment: {cj.get('environment')}")


def publish_curseforge():
    token = os.environ.get("CURSEFORGE_TOKEN", "").strip()
    project_id = os.environ.get("ECHO_CURSEFORGE_PROJECT_ID", "").strip()
    if not token or not project_id:
        print("[CurseForge] Waiting for ECHO_CURSEFORGE_PROJECT_ID — skipping CurseForge upload for now.")
        return

    hdrs = {"X-Api-Token": token, "User-Agent": USER_AGENT}
    _, types_raw = http_request("https://minecraft.curseforge.com/api/game/version-types", headers=hdrs)
    version_types = json.loads(types_raw)
    _, vers_raw = http_request("https://minecraft.curseforge.com/api/game/versions", headers=hdrs)
    all_versions = json.loads(vers_raw)

    mc_type_ids = {t["id"] for t in version_types if str(t.get("slug", "")).startswith("minecraft-1-21")}
    loader_type_ids = {t["id"] for t in version_types if t.get("slug") == "modloader"}
    java_type_ids = {t["id"] for t in version_types if t.get("slug") == "java"}
    env_type_ids = {t["id"] for t in version_types if t.get("slug") == "environment"}

    ids = []
    for entry in all_versions:
        name = entry.get("name")
        t_id = entry.get("gameVersionTypeID")
        if name in ("1.21", "1.21.1") and t_id in mc_type_ids:
            ids.append(entry["id"])
        elif name == "Fabric" and t_id in loader_type_ids:
            ids.append(entry["id"])
        elif name == "Java 21" and t_id in java_type_ids:
            ids.append(entry["id"])
        elif name in ("Client", "Server") and t_id in env_type_ids:
            ids.append(entry["id"])
    ids = sorted(set(ids))
    print(f"[CurseForge] Uploading Echo Compass to project {project_id} with version IDs: {ids}")

    with open(JAR_PATH, "rb") as f:
        jar_bytes = f.read()
    metadata = {
        "changelog": CHANGELOG_MD,
        "changelogType": "markdown",
        "displayName": "Echo Compass 1.0.0 (Fabric 1.21–1.21.1)",
        "gameVersions": ids,
        "releaseType": "release",
        "relations": {"projects": [{"slug": "fabric-api", "type": "requiredDependency"}]},
    }
    body_bytes, content_type = encode_multipart(
        fields=[("metadata", json.dumps(metadata))],
        files=[("file", os.path.basename(JAR_PATH), jar_bytes, "application/java-archive")],
    )
    _, resp_raw = http_request(
        f"https://minecraft.curseforge.com/api/projects/{project_id}/upload-file",
        method="POST",
        headers={"X-Api-Token": token, "Content-Type": content_type, "User-Agent": USER_AGENT},
        data=body_bytes,
    )
    resp_json = json.loads(resp_raw)
    print(f"[CurseForge] Uploaded Echo Compass! File ID: {resp_json.get('id')}")


def main():
    publish_modrinth()
    publish_curseforge()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
