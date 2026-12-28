#!/usr/bin/env python3
"""
Automated Modrinth & CurseForge publisher for MC 26.1.2 & 26.4.1 ports of
Hollow Chime (MvIW1YQJ / 1910865) and Echo Compass (UBgFWSJf / 1910956).
"""
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

USER_AGENT = "apex-abhi/ports-26x/1.0.1 (github-actions-publisher)"

PORTS = [
    {
        "title": "Echo Compass",
        "jar": "dist-ports/echocompass-1.0.1+mc26.1.2.jar",
        "version_number": "1.0.1+mc26.1.2",
        "display_name": "Echo Compass 1.0.1 (Fabric 26.1–26.1.2)",
        "mc_versions": ["26.1", "26.1.1", "26.1.2"],
        "modrinth_id": "UBgFWSJf",
        "curseforge_id": "1910956",
        "changelog": "### Echo Compass 1.0.1 — Fabric 26.1–26.1.2 (Java 25)\nNative port for Minecraft 26.1–26.1.2 with `SavedDataType` + Codec storage and 26.x items/recipes.",
    },
    {
        "title": "Echo Compass",
        "jar": "dist-ports/echocompass-1.0.1+mc26.2.jar",
        "version_number": "1.0.1+mc26.2",
        "display_name": "Echo Compass 1.0.1 (Fabric 26.2)",
        "mc_versions": ["26.2"],
        "modrinth_id": "UBgFWSJf",
        "curseforge_id": "1910956",
        "changelog": "### Echo Compass 1.0.1 — Fabric 26.2 (Java 25)\nNative port for Minecraft 26.2 with `SavedDataType` + Codec storage and 26.x items/recipes.",
    },
    {
        "title": "Echo Compass",
        "jar": "dist-ports/echocompass-1.0.1+mc26.3.jar",
        "version_number": "1.0.1+mc26.3",
        "display_name": "Echo Compass 1.0.1 (Fabric 26.3)",
        "mc_versions": ["26.3"],
        "modrinth_id": "UBgFWSJf",
        "curseforge_id": "1910956",
        "changelog": "### Echo Compass 1.0.1 — Fabric 26.3 (Java 25)\nNative port for Minecraft 26.3 with `SavedDataType` + Codec storage and 26.x items/recipes.",
    },
    {
        "title": "Echo Compass",
        "jar": "dist-ports/echocompass-1.0.1+mc26.4.1.jar",
        "version_number": "1.0.1+mc26.4.1",
        "display_name": "Echo Compass 1.0.1 (Fabric 26.4–26.4.1)",
        "mc_versions": ["26.4", "26.4.1"],
        "modrinth_id": "UBgFWSJf",
        "curseforge_id": "1910956",
        "changelog": "### Echo Compass 1.0.1 — Fabric 26.4–26.4.1 (Java 25)\nNative port for latest Minecraft 26.4–26.4.1 with `SavedDataType` + Codec storage and 26.x items/recipes.",
    },
    {
        "title": "Hollow Chime",
        "jar": "dist-ports/hollowchime-1.0.1+mc26.1.2.jar",
        "version_number": "1.0.1+mc26.1.2",
        "display_name": "Hollow Chime 1.0.1 (Fabric 26.1–26.1.2)",
        "mc_versions": ["26.1", "26.1.1", "26.1.2"],
        "modrinth_id": "MvIW1YQJ",
        "curseforge_id": "1910865",
        "changelog": "### Hollow Chime 1.0.1 — Fabric 26.1–26.1.2 (Java 25)\nNative port for Minecraft 26.1–26.1.2 with `MobRenderer` + `EntityRenderState` + `ModelLayerRegistry`.",
    },
    {
        "title": "Hollow Chime",
        "jar": "dist-ports/hollowchime-1.0.1+mc26.2.jar",
        "version_number": "1.0.1+mc26.2",
        "display_name": "Hollow Chime 1.0.1 (Fabric 26.2)",
        "mc_versions": ["26.2"],
        "modrinth_id": "MvIW1YQJ",
        "curseforge_id": "1910865",
        "changelog": "### Hollow Chime 1.0.1 — Fabric 26.2 (Java 25)\nNative port for Minecraft 26.2 with `MobRenderer` + `EntityRenderState` + `ModelLayerRegistry`.",
    },
    {
        "title": "Hollow Chime",
        "jar": "dist-ports/hollowchime-1.0.1+mc26.3.jar",
        "version_number": "1.0.1+mc26.3",
        "display_name": "Hollow Chime 1.0.1 (Fabric 26.3)",
        "mc_versions": ["26.3"],
        "modrinth_id": "MvIW1YQJ",
        "curseforge_id": "1910865",
        "changelog": "### Hollow Chime 1.0.1 — Fabric 26.3 (Java 25)\nNative port for Minecraft 26.3 with `MobRenderer` + `EntityRenderState` + `ModelLayerRegistry`.",
    },
    {
        "title": "Hollow Chime",
        "jar": "dist-ports/hollowchime-1.0.1+mc26.4.1.jar",
        "version_number": "1.0.1+mc26.4.1",
        "display_name": "Hollow Chime 1.0.1 (Fabric 26.4–26.4.1)",
        "mc_versions": ["26.4", "26.4.1"],
        "modrinth_id": "MvIW1YQJ",
        "curseforge_id": "1910865",
        "changelog": "### Hollow Chime 1.0.1 — Fabric 26.4–26.4.1 (Java 25)\nNative port for latest Minecraft 26.4–26.4.1 with `MobRenderer` + `EntityRenderState` + `ModelLayerRegistry`.",
    },
]


def encode_multipart(fields, files):
    boundary = f"----Ports26x{uuid.uuid4().hex}"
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


def main():
    cf_token = os.environ.get("CURSEFORGE_TOKEN", "").strip()
    mr_token = os.environ.get("MODRINTH_TOKEN", "").strip()

    cf_hdrs = {"X-Api-Token": cf_token, "User-Agent": USER_AGENT}
    _, types_raw = http_request("https://minecraft.curseforge.com/api/game/version-types", headers=cf_hdrs)
    version_types = json.loads(types_raw)
    _, vers_raw = http_request("https://minecraft.curseforge.com/api/game/versions", headers=cf_hdrs)
    all_versions = json.loads(vers_raw)

    mc_type_ids = {t["id"] for t in version_types if str(t.get("slug", "")).startswith("minecraft")}
    loader_type_ids = {t["id"] for t in version_types if t.get("slug") == "modloader"}
    java_type_ids = {t["id"] for t in version_types if t.get("slug") == "java"}
    env_type_ids = {t["id"] for t in version_types if t.get("slug") == "environment"}

    mr_hdrs = {"Authorization": mr_token, "User-Agent": USER_AGENT}
    existing_mr = {}
    for pid in ("UBgFWSJf", "MvIW1YQJ"):
        _, raw = http_request(f"https://api.modrinth.com/v2/project/{pid}/version", headers=mr_hdrs)
        existing_mr[pid] = {v.get("version_number"): v.get("id") for v in json.loads(raw)}

    for p in PORTS:
        jar_path = p["jar"]
        if not os.path.isfile(jar_path):
            print(f"[SKIP] Missing JAR (build failed or skipped): {jar_path}")
            continue
        with open(jar_path, "rb") as f:
            jar_bytes = f.read()

        # --- CurseForge ---
        ids = []
        matched_mc = []
        for entry in all_versions:
            name = entry.get("name")
            t_id = entry.get("gameVersionTypeID")
            if name in p["mc_versions"] and t_id in mc_type_ids:
                ids.append(entry["id"])
                matched_mc.append((name, entry["id"]))
            elif name == "Fabric" and t_id in loader_type_ids:
                ids.append(entry["id"])
            elif name == "Java 25" and t_id in java_type_ids:
                ids.append(entry["id"])
            elif name in ("Client", "Server") and t_id in env_type_ids:
                ids.append(entry["id"])
        ids = sorted(set(ids))
        print(f"[CurseForge] {p['display_name']} -> matched MC: {matched_mc}, all IDs: {ids}")
        if not matched_mc:
            print(f"[CurseForge] WARNING: No matching MC version IDs for {p['mc_versions']} — skipping CF upload!")
        else:
            metadata = {
                "changelog": p["changelog"],
                "changelogType": "markdown",
                "displayName": p["display_name"],
                "gameVersions": ids,
                "releaseType": "release",
                "relations": {"projects": [{"slug": "fabric-api", "type": "requiredDependency"}]},
            }
            body_bytes, content_type = encode_multipart(
                fields=[("metadata", json.dumps(metadata))],
                files=[("file", os.path.basename(jar_path), jar_bytes, "application/java-archive")],
            )
            _, resp_raw = http_request(
                f"https://minecraft.curseforge.com/api/projects/{p['curseforge_id']}/upload-file",
                method="POST",
                headers={"X-Api-Token": cf_token, "Content-Type": content_type, "User-Agent": USER_AGENT},
                data=body_bytes,
            )
            print(f"[CurseForge] Uploaded {p['display_name']} -> File ID: {json.loads(resp_raw).get('id')}")

        # --- Modrinth ---
        pid = p["modrinth_id"]
        vnum = p["version_number"]
        if vnum in existing_mr[pid]:
            print(f"[Modrinth] {p['display_name']} already exists -> ID: {existing_mr[pid][vnum]} (skipping)")
        else:
            version_data = {
                "name": p["display_name"],
                "version_number": vnum,
                "changelog": p["changelog"],
                "dependencies": [{"project_id": "P7dR8mSH", "dependency_type": "required"}],
                "game_versions": p["mc_versions"],
                "version_type": "release",
                "loaders": ["fabric"],
                "featured": True,
                "project_id": pid,
                "file_parts": ["file"],
                "primary_file": "file",
            }
            body_bytes, content_type = encode_multipart(
                fields=[("data", json.dumps(version_data))],
                files=[("file", os.path.basename(jar_path), jar_bytes, "application/java-archive")],
            )
            req_hdrs = dict(mr_hdrs)
            req_hdrs["Content-Type"] = content_type
            _, v_resp = http_request("https://api.modrinth.com/v2/version", method="POST", headers=req_hdrs, data=body_bytes)
            print(f"[Modrinth] Uploaded {p['display_name']} -> Version ID: {json.loads(v_resp).get('id')}")

    # Confirm AI disclosures on both projects
    patch_hdrs = dict(mr_hdrs)
    patch_hdrs["Content-Type"] = "application/json"
    for pid in ("UBgFWSJf", "MvIW1YQJ"):
        code, _ = http_request(
            f"https://api.modrinth.com/v3/project/{pid}/disclosures",
            method="PATCH",
            headers=patch_hdrs,
            data=json.dumps({
                "set": [{"type": "ai_content", "uses": ["code", "assets", "text"]}],
                "remove": [],
            }).encode("utf-8"),
        )
        print(f"[Modrinth] AI disclosure confirmed for {pid}: HTTP {code}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
