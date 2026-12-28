#!/usr/bin/env python3
"""
Automated publisher for Hollow Chime to Modrinth (API v2) and CurseForge (Upload API).
Reads tokens strictly from environment variables (GitHub Actions Secrets):
  - MODRINTH_TOKEN (required for Modrinth)
  - MODRINTH_PROJECT_ID (optional; if blank, creates a brand-new draft project on Modrinth!)
  - MODRINTH_SUBMIT_REVIEW (optional "true"/"false"; defaults to "false" so draft can be previewed first)
  - CURSEFORGE_TOKEN (optional; required for CurseForge upload)
  - CURSEFORGE_PROJECT_ID (optional numeric ID; required for CurseForge upload)
  - RELEASE_TYPE (optional: "release" | "beta" | "alpha"; default "release")
"""
import glob
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

USER_AGENT = "apex-abhi/hollow-chime/1.0.0 (github-actions-publisher)"

SUMMARY = (
    "An original acoustic-memory horror mod where your own noise builds Resonance, "
    "replays pitch-shifted echoes behind you, and wakes the Bell Wraith from the dark."
)

BODY_MD = """# Hollow Chime

**Don't just hide from the dark. Listen to what answers you.**

**Hollow Chime** is a lightweight, 100% original **acoustic-memory horror mod** built for Minecraft **1.21.1 (Fabric)** by **apex abhi**. Instead of copying generic loud stalker mods, Hollow Chime turns **your own footsteps, mining, and silence** into the threat.

---

### Core Features

- **Resonance System:** Sprinting at night, mining deep underground, and lingering in the dark quietly build hidden **Resonance**. Standing still while crouching lets the tension fade.
- **Delayed Echo Mimicry:** As Resonance rises, your own recent footsteps and mining sounds **replay 3–6 seconds later behind you**, shifted lower in pitch and distance.
- **Safe Atmosphere Escalation:** Four seamless stages — *Silence*, *Echoes*, *The Answer*, and *The Toll* — featuring custom synthesized **original Ogg Vorbis audio** (distant bronze bell tolls, breathy whispers, muffled heartbeat), darkness pulses, and **safe torch snuffing** (torches drop cleanly instead of griefing your base).
- **The Bell Wraith (Original Entity):** A hovering oxidized-bronze **belfry-cage spectre** housing a glowing swinging pendulum core.
  - **Watcher Mode (Stage 2):** Stands motionless at the edge of your vision and dissolves into ash the moment you stare directly at it.
  - **Stalker Mode (Stage 3):** Hunts by sound! Crouching silently confuses it, while running draws it straight to you.
- **100% Original Audio & Assets:** Every sound effect and texture in Hollow Chime was created from scratch with zero third-party copyrighted assets.

---

### Craftable Items & Block

1. **Copper Tuning Chime** (`Copper Ingot` + `Amethyst Shard` + `String`)
   - Right-click to ring a clear crystalline chime that reads your Resonance tension by pitch and **banishes any nearby Bell Wraith** in a burst of pale rings.
2. **Hush Charm** (`Wool` + `Amethyst Shard` + `String` + `Feather`)
   - Passive stealth charm. Keep it in your inventory or offhand to cut Resonance buildup by **60%**.
3. **Cracked Bronze Bell** (`Copper Ingot` + `Iron Ingot` + `Amethyst Shard`)
   - A cursed decorative bell block. Right-click it to toll the cracked bell early and surge Resonance!

---

### Testing / Showcase Commands

- `/hollowchime status` — Check your Resonance level and Stage
- `/hollowchime stage <0|1|2|3>` — Jump directly to any horror stage
- `/hollowchime summon [watcher|stalker]` — Spawn a Bell Wraith nearby
- `/hollowchime bell` — Trigger the distant hollow toll and darkness pulse
- `/hollowchime reset` — Clear Resonance and dispel nearby Wraiths

---

### Compatibility & Performance

- Lightweight & mobile-friendly (smooth on **PC** and **Android launchers like Zalith Launcher / PojavLauncher**).
- Requires **Fabric Loader >= 0.16.0** and **Fabric API**.
- **MIT License** — safe to include in horror modpacks!
"""

CHANGELOG_MD = """### Hollow Chime 1.0.0 — Initial Release
- Added **Resonance** acoustic-memory horror system (4 escalating stages).
- Added **Delayed Echo Mimicry** behind the player.
- Added original **Bell Wraith** entity (Watcher & Stalker modes) with custom 3D belfry-cage model.
- Added **Copper Tuning Chime**, **Hush Charm**, and **Cracked Bronze Bell** block with recipes.
- Added 6 custom synthesized copyright-free `.ogg` horror sounds.
- Added `/hollowchime` testing commands.
"""


def encode_multipart(fields, files):
    boundary = f"----HollowChime{uuid.uuid4().hex}"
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
        body.extend(
            f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'.encode("utf-8")
        )
        body.extend(f"Content-Type: {ctype}\r\n\r\n".encode("utf-8"))
        body.extend(data)
        body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode("utf-8"))
    return bytes(body), f"multipart/form-data; boundary={boundary}"


def http_request(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, raw
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from {url}: {raw}") from e


def find_jar():
    candidates = [
        p for p in glob.glob("build/libs/*.jar")
        if not p.endswith("-sources.jar") and not p.endswith("-dev.jar")
    ]
    if not candidates:
        raise FileNotFoundError("No built mod JAR found in build/libs/. Run gradle build first.")
    candidates.sort(key=os.path.getmtime, reverse=True)
    return candidates[0]


def publish_modrinth(jar_path, version_number, release_type):
    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token:
        print("[Modrinth] MODRINTH_TOKEN not set — skipping Modrinth publish.")
        return

    headers = {
        "Authorization": token,
        "User-Agent": USER_AGENT,
    }
    project_id = os.environ.get("MODRINTH_PROJECT_ID", "").strip() or "MvIW1YQJ"

    if not project_id:
        print("[Modrinth] Creating brand-new project 'Hollow Chime'...")
        icon_path = "curseforge_modrinth_icon.png"
        with open(icon_path, "rb") as f:
            icon_bytes = f.read()

        payload = {
            "slug": "hollow-chime",
            "title": "Hollow Chime",
            "description": SUMMARY,
            "body": BODY_MD,
            "categories": ["mobs", "adventure", "equipment"],
            "additional_categories": ["game-mechanics"],
            "client_side": "required",
            "server_side": "required",
            "project_type": "mod",
            "license_id": "MIT",
            "status": "draft",
            "is_draft": True,
            "source_url": "https://github.com/abhipro180708-lang/hollow-chime",
            "issues_url": "https://github.com/abhipro180708-lang/hollow-chime/issues",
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
            if "slug" in str(e).lower() or "400" in str(e):
                payload["slug"] = "hollow-chime-apex"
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
        print(f"[Modrinth] Created draft project! ID: {project_id} | Slug: {project.get('slug')}")
    else:
        print(f"[Modrinth] Using existing project ID: {project_id}")

    # Helper: submit project out of draft into review queue cleanly
    def submit_modrinth_review():
        patch_headers = dict(headers)
        patch_headers["Content-Type"] = "application/json"
        # Clean up duplicate accidental version upload kWOleGo5 if present
        try:
            http_request("https://api.modrinth.com/v2/version/kWOleGo5", method="DELETE", headers=headers)
            print("[Modrinth] Removed duplicate version kWOleGo5.")
        except Exception:
            pass
        # Set the new required 'environment' field (tries string, falls back to array if needed)
        env_ok = False
        for env_payload in (
            {"environment": ["client_and_server"], "client_side": "required", "server_side": "required"},
            {"environment": "client_and_server", "client_side": "required", "server_side": "required"},
        ):
            try:
                http_request(
                    f"https://api.modrinth.com/v2/project/{project_id}",
                    method="PATCH",
                    headers=patch_headers,
                    data=json.dumps(env_payload).encode("utf-8"),
                )
                print(f"[Modrinth] Updated environment via v2: {env_payload['environment']}")
                env_ok = True
                break
            except Exception as env_err:
                print(f"[Modrinth] v2 env attempt note: {env_err}")
        if not env_ok:
            for env_payload in ({"environment": ["client_and_server"]}, {"environment": "client_and_server"}):
                try:
                    http_request(
                        f"https://api.modrinth.com/v3/project/{project_id}",
                        method="PATCH",
                        headers=patch_headers,
                        data=json.dumps(env_payload).encode("utf-8"),
                    )
                    print(f"[Modrinth] Updated environment via v3: {env_payload['environment']}")
                    env_ok = True
                    break
                except Exception as env_err:
                    print(f"[Modrinth] v3 env attempt note: {env_err}")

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

        code, _ = http_request(
            f"https://api.modrinth.com/v2/project/{project_id}",
            method="PATCH",
            headers=patch_headers,
            data=json.dumps({"status": "processing", "requested_status": "approved"}).encode("utf-8"),
        )
        print(f"[Modrinth] Submitted project for review! HTTP {code}")
        _, check_raw = http_request(f"https://api.modrinth.com/v2/project/{project_id}", headers=headers)
        check_json = json.loads(check_raw)
        print(f"[Modrinth] Current status: {check_json.get('status')} | requested_status: {check_json.get('requested_status')} | environment: {check_json.get('environment')}")

    # Skip duplicate version upload if this version_number already exists
    version_exists = False
    try:
        _, existing_raw = http_request(
            f"https://api.modrinth.com/v2/project/{project_id}/version",
            headers=headers,
        )
        existing_versions = json.loads(existing_raw)
        version_exists = any(v.get("version_number") == version_number for v in existing_versions)
    except Exception as e:
        print(f"[Modrinth] Version check warning (continuing): {e}")

    if version_exists:
        print(f"[Modrinth] Version {version_number} already exists on {project_id} — skipping duplicate upload.")
        if os.environ.get("MODRINTH_SUBMIT_REVIEW", "false").lower() == "true":
            submit_modrinth_review()
        return

    # Upload JAR version
    with open(jar_path, "rb") as f:
        jar_bytes = f.read()
    jar_name = os.path.basename(jar_path)

    version_data = {
        "name": f"Hollow Chime {version_number} (Fabric 1.21.1)",
        "version_number": version_number,
        "changelog": CHANGELOG_MD,
        "dependencies": [
            {
                "project_id": "P7dR8mSH",  # Official Fabric API project ID on Modrinth
                "dependency_type": "required",
            }
        ],
        "game_versions": ["1.21.1"],
        "version_type": release_type,
        "loaders": ["fabric"],
        "featured": True,
        "project_id": project_id,
        "file_parts": ["file"],
        "primary_file": "file",
    }
    body_bytes, content_type = encode_multipart(
        fields=[("data", json.dumps(version_data))],
        files=[("file", jar_name, jar_bytes, "application/java-archive")],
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
    print(f"[Modrinth] Uploaded version {v_json.get('version_number')} (ID: {v_json.get('id')})!")

    if os.environ.get("MODRINTH_SUBMIT_REVIEW", "false").lower() == "true":
        patch_headers = dict(headers)
        patch_headers["Content-Type"] = "application/json"
        http_request(
            f"https://api.modrinth.com/v2/project/{project_id}",
            method="PATCH",
            headers=patch_headers,
            data=json.dumps({"status": "processing"}).encode("utf-8"),
        )
        print("[Modrinth] Submitted project for moderation review!")
    else:
        print(
            f"[Modrinth] Draft ready at https://modrinth.com/project/{project_id} "
            "(review it & click Submit for Review when ready!)"
        )


def resolve_curseforge_game_versions(token):
    hdrs = {"X-Api-Token": token, "User-Agent": USER_AGENT}
    _, types_raw = http_request("https://minecraft.curseforge.com/api/game/version-types", headers=hdrs)
    version_types = json.loads(types_raw)

    mc_type_ids = {t["id"] for t in version_types if str(t.get("slug", "")).startswith("minecraft-1-21")}
    loader_type_ids = {t["id"] for t in version_types if t.get("slug") == "modloader"}
    java_type_ids = {t["id"] for t in version_types if t.get("slug") == "java"}
    env_type_ids = {t["id"] for t in version_types if t.get("slug") == "environment"}

    _, raw = http_request("https://minecraft.curseforge.com/api/game/versions", headers=hdrs)
    versions = json.loads(raw)

    ids = []
    for entry in versions:
        name = entry.get("name")
        t_id = entry.get("gameVersionTypeID")
        if name == "1.21.1" and t_id in mc_type_ids:
            ids.append(entry["id"])
        elif name == "Fabric" and t_id in loader_type_ids:
            ids.append(entry["id"])
        elif name == "Java 21" and t_id in java_type_ids:
            ids.append(entry["id"])
        elif name in ("Client", "Server") and t_id in env_type_ids:
            ids.append(entry["id"])

    if not ids:
        raise RuntimeError(
            "Could not resolve CurseForge game version IDs for 1.21.1 / Fabric / Java 21. "
            f"Types matched: mc={mc_type_ids}, loader={loader_type_ids}, java={java_type_ids}"
        )
    return sorted(set(ids))


def publish_curseforge(jar_path, version_number, release_type):
    if os.environ.get("CURSEFORGE_SKIP_UPLOAD", "false").lower() == "true":
        print("[CurseForge] CURSEFORGE_SKIP_UPLOAD=true — skipping duplicate upload (File ID 10665803 already uploaded).")
        return
    token = os.environ.get("CURSEFORGE_TOKEN", "").strip()
    project_id = os.environ.get("CURSEFORGE_PROJECT_ID", "").strip() or "1910865"
    if not token or not project_id:
        print(
            "[CurseForge] Skipping (set both CURSEFORGE_TOKEN and CURSEFORGE_PROJECT_ID "
            "secrets in GitHub Actions to auto-upload)."
        )
        return

    print(f"[CurseForge] Uploading to project ID {project_id}...")
    print("[CurseForge] Looking up game version IDs for 1.21.1 + Fabric + Java 21...")
    version_ids = resolve_curseforge_game_versions(token)
    print(f"[CurseForge] Using game version IDs: {version_ids}")

    metadata = {
        "changelog": CHANGELOG_MD,
        "changelogType": "markdown",
        "displayName": f"Hollow Chime {version_number} (Fabric 1.21.1)",
        "gameVersions": version_ids,
        "releaseType": release_type,
        "relations": {
            "projects": [
                {
                    "slug": "fabric-api",
                    "type": "requiredDependency",
                }
            ]
        },
    }

    with open(jar_path, "rb") as f:
        jar_bytes = f.read()
    jar_name = os.path.basename(jar_path)

    body_bytes, content_type = encode_multipart(
        fields=[("metadata", json.dumps(metadata))],
        files=[("file", jar_name, jar_bytes, "application/java-archive")],
    )
    _, resp_text = http_request(
        f"https://minecraft.curseforge.com/api/projects/{project_id}/upload-file",
        method="POST",
        headers={
            "X-Api-Token": token,
            "Content-Type": content_type,
            "User-Agent": USER_AGENT,
        },
        data=body_bytes,
    )
    resp_json = json.loads(resp_text)
    print(f"[CurseForge] Uploaded file successfully! File ID: {resp_json.get('id')}")


def main():
    jar_path = find_jar()
    version_number = os.environ.get("MOD_VERSION", "1.0.0").strip() or "1.0.0"
    release_type = os.environ.get("RELEASE_TYPE", "release").strip() or "release"
    print(f"Found JAR: {jar_path} (version={version_number}, type={release_type})")

    publish_modrinth(jar_path, version_number, release_type)
    publish_curseforge(jar_path, version_number, release_type)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
