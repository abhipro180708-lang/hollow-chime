#!/usr/bin/env python3
"""
Uploads verified multi-version Fabric port JARs of Hollow Chime to BOTH:
  - Modrinth project MvIW1YQJ
  - CurseForge project 1910865

Reads tokens strictly from GitHub Actions Secrets:
  - MODRINTH_TOKEN
  - CURSEFORGE_TOKEN
"""
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

USER_AGENT = "apex-abhi/hollow-chime/1.0.0 (multi-version-publisher)"
MODRINTH_PROJECT_ID = os.environ.get("MODRINTH_PROJECT_ID", "").strip() or "MvIW1YQJ"
CURSEFORGE_PROJECT_ID = os.environ.get("CURSEFORGE_PROJECT_ID", "").strip() or "1910865"

PORTS = [
    {
        "mc_version": "1.20.1",
        "mc_type_prefix": "minecraft-1-20",
        "java_version": "Java 17",
        "version_number": "1.0.0+mc1.20.1",
        "display_name": "Hollow Chime 1.0.0 (Fabric 1.20.1)",
        "jar_path": "release/hollowchime-1.0.0+mc1.20.1.jar",
        "changelog": (
            "### Hollow Chime 1.0.0 — Minecraft 1.20.1 (Fabric) Port\n"
            "- Full port of **Hollow Chime** for Minecraft **1.20.1** (Java 17+).\n"
            "- Includes the Resonance acoustic-memory horror system, delayed echo mimicry, "
            "Bell Wraith entity (Watcher & Stalker modes), Copper Tuning Chime, Hush Charm, "
            "Cracked Bronze Bell block, 6 custom original `.ogg` sounds, and `/hollowchime` commands."
        ),
    },
    {
        "mc_version": "1.21.4",
        "mc_type_prefix": "minecraft-1-21",
        "java_version": "Java 21",
        "version_number": "1.0.0+mc1.21.4",
        "display_name": "Hollow Chime 1.0.0 (Fabric 1.21.4)",
        "jar_path": "release/hollowchime-1.0.0+mc1.21.4.jar",
        "changelog": (
            "### Hollow Chime 1.0.0 — Minecraft 1.21.4 (Fabric) Port\n"
            "- Full port of **Hollow Chime** for Minecraft **1.21.4** (Java 21+).\n"
            "- Updated for 1.21.4 EntityRenderState, item model definitions, and RegistryKeys.\n"
            "- Includes the Resonance acoustic-memory horror system, delayed echo mimicry, "
            "Bell Wraith entity, Copper Tuning Chime, Hush Charm, Cracked Bronze Bell block, "
            "6 custom original `.ogg` sounds, and `/hollowchime` commands."
        ),
    },
]


def encode_multipart(fields, files):
    boundary = f"----HollowChimePort{uuid.uuid4().hex}"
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
        with urllib.request.urlopen(req, timeout=90) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from {url}: {raw}") from e


def upload_modrinth_ports(token):
    if not token:
        print("[Modrinth] MODRINTH_TOKEN missing — skipping.")
        return
    headers = {"Authorization": token, "User-Agent": USER_AGENT}
    _, existing_raw = http_request(
        f"https://api.modrinth.com/v2/project/{MODRINTH_PROJECT_ID}/version",
        headers=headers,
    )
    existing_nums = {v.get("version_number") for v in json.loads(existing_raw)}

    for port in PORTS:
        if port["version_number"] in existing_nums:
            print(f"[Modrinth] {port['version_number']} already uploaded — skipping duplicate.")
            continue
        jar_path = port["jar_path"]
        if not os.path.exists(jar_path):
            raise FileNotFoundError(f"Missing JAR: {jar_path}")
        with open(jar_path, "rb") as f:
            jar_bytes = f.read()
        jar_name = os.path.basename(jar_path)

        version_data = {
            "name": port["display_name"],
            "version_number": port["version_number"],
            "changelog": port["changelog"],
            "dependencies": [
                {"project_id": "P7dR8mSH", "dependency_type": "required"}
            ],
            "game_versions": [port["mc_version"]],
            "version_type": "release",
            "loaders": ["fabric"],
            "featured": port["mc_version"] == "1.20.1",
            "project_id": MODRINTH_PROJECT_ID,
            "file_parts": ["file"],
            "primary_file": "file",
        }
        body_bytes, content_type = encode_multipart(
            fields=[("data", json.dumps(version_data))],
            files=[("file", jar_name, jar_bytes, "application/java-archive")],
        )
        req_headers = dict(headers)
        req_headers["Content-Type"] = content_type
        _, resp_raw = http_request(
            "https://api.modrinth.com/v2/version",
            method="POST",
            headers=req_headers,
            data=body_bytes,
        )
        resp_json = json.loads(resp_raw)
        print(f"[Modrinth] Uploaded {port['version_number']} -> Version ID: {resp_json.get('id')}")


def upload_curseforge_ports(token):
    if not token:
        print("[CurseForge] CURSEFORGE_TOKEN missing — skipping.")
        return
    hdrs = {"X-Api-Token": token, "User-Agent": USER_AGENT}
    _, types_raw = http_request("https://minecraft.curseforge.com/api/game/version-types", headers=hdrs)
    version_types = json.loads(types_raw)
    _, vers_raw = http_request("https://minecraft.curseforge.com/api/game/versions", headers=hdrs)
    all_versions = json.loads(vers_raw)

    loader_type_ids = {t["id"] for t in version_types if t.get("slug") == "modloader"}
    java_type_ids = {t["id"] for t in version_types if t.get("slug") == "java"}
    env_type_ids = {t["id"] for t in version_types if t.get("slug") == "environment"}

    for port in PORTS:
        mc_type_ids = {
            t["id"] for t in version_types
            if str(t.get("slug", "")).startswith(port["mc_type_prefix"])
        }
        ids = []
        for entry in all_versions:
            name = entry.get("name")
            t_id = entry.get("gameVersionTypeID")
            if name == port["mc_version"] and t_id in mc_type_ids:
                ids.append(entry["id"])
            elif name == "Fabric" and t_id in loader_type_ids:
                ids.append(entry["id"])
            elif name == port["java_version"] and t_id in java_type_ids:
                ids.append(entry["id"])
            elif name in ("Client", "Server") and t_id in env_type_ids:
                ids.append(entry["id"])
        ids = sorted(set(ids))
        print(f"[CurseForge] Uploading {port['version_number']} with version IDs: {ids}")

        jar_path = port["jar_path"]
        with open(jar_path, "rb") as f:
            jar_bytes = f.read()
        jar_name = os.path.basename(jar_path)

        metadata = {
            "changelog": port["changelog"],
            "changelogType": "markdown",
            "displayName": port["display_name"],
            "gameVersions": ids,
            "releaseType": "release",
            "relations": {
                "projects": [{"slug": "fabric-api", "type": "requiredDependency"}]
            },
        }
        body_bytes, content_type = encode_multipart(
            fields=[("metadata", json.dumps(metadata))],
            files=[("file", jar_name, jar_bytes, "application/java-archive")],
        )
        _, resp_raw = http_request(
            f"https://minecraft.curseforge.com/api/projects/{CURSEFORGE_PROJECT_ID}/upload-file",
            method="POST",
            headers={
                "X-Api-Token": token,
                "Content-Type": content_type,
                "User-Agent": USER_AGENT,
            },
            data=body_bytes,
        )
        resp_json = json.loads(resp_raw)
        print(f"[CurseForge] Uploaded {port['version_number']} -> File ID: {resp_json.get('id')}")


def main():
    upload_modrinth_ports(os.environ.get("MODRINTH_TOKEN", "").strip())
    upload_curseforge_ports(os.environ.get("CURSEFORGE_TOKEN", "").strip())


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
