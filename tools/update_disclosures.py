#!/usr/bin/env python3
"""
Enables honest AI disclosures on Hollow Chime (MvIW1YQJ) and Echo Compass (UBgFWSJf)
via Modrinth API, and appends a clear AI Disclosure section to their descriptions.
Also updates project JSON disclosure fields if supported by the v2/v3 API.
"""
import json
import os
import sys
import urllib.error
import urllib.request

USER_AGENT = "apex-abhi/mod-publisher/1.0.0 (disclosure-updater)"
TARGETS = [
    ("MvIW1YQJ", "Hollow Chime"),
    ("UBgFWSJf", "Echo Compass"),
]
DISCLOSURE_LIST = ["ai_content", "ai_content_code", "ai_content_assets", "ai_content_text"]
DISCLOSURE_NOTE = (
    "\n\n---\n\n"
    "### Transparency & AI Disclosure\n"
    "- **Code & Writing:** Developed with AI pair-programming assistance (reviewed, compiled, and packaged cleanly under the MIT License).\n"
    "- **Cover Icon:** The 512×512 project icon was generated with AI assistance.\n"
    "- **In-Game Textures & Audio:** Procedurally generated from scratch using original Python scripts (`tools/generate_assets.py` & `tools/generate_audio.py`). No third-party copyrighted assets were used.\n"
    "- **Runtime:** Does **not** use any AI models or telemetry at runtime.\n"
)


def http_req(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} {method} {url}: {raw}") from e


def main():
    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token:
        print("ERROR: MODRINTH_TOKEN missing", file=sys.stderr)
        sys.exit(1)

    headers = {"Authorization": token, "User-Agent": USER_AGENT}
    patch_headers = dict(headers)
    patch_headers["Content-Type"] = "application/json"

    # List all projects on the account (info only — we only modify our 2 projects)
    try:
        _, user_raw = http_req("https://api.modrinth.com/v2/user", headers=headers)
        user = json.loads(user_raw)
        uid = user["id"]
        _, projs_raw = http_req(f"https://api.modrinth.com/v2/user/{uid}/projects", headers=headers)
        print(f"Account user: {user.get('username')} | Total projects: {len(json.loads(projs_raw))}")
        for p in json.loads(projs_raw):
            print(f"  - {p.get('id')} | {p.get('title')} | status={p.get('status')} | requested={p.get('requested_status')}")
    except Exception as e:
        print(f"Account listing note: {e}")

    for pid, label in TARGETS:
        print(f"\n=== Updating {label} ({pid}) ===")
        _, proj_raw = http_req(f"https://api.modrinth.com/v2/project/{pid}", headers=headers)
        proj = json.loads(proj_raw)
        print("Existing v2 disclosure-like keys:", [k for k in proj.keys() if "disclos" in k.lower() or "ai" in k.lower()])

        # Inspect v3 project keys to see exact disclosure schema
        try:
            _, v3_raw = http_req(f"https://api.modrinth.com/v3/project/{pid}", headers=headers)
            v3 = json.loads(v3_raw)
            print("Existing v3 disclosure-like keys:", {k: v3[k] for k in v3.keys() if "disclos" in k.lower() or "ai" in k.lower()})
        except Exception as e:
            print(f"v3 GET note: {e}")

        # 1. Try setting structured disclosure flags via v2 and v3
        structured_ok = False
        for base_url in (
            f"https://api.modrinth.com/v2/project/{pid}",
            f"https://api.modrinth.com/v3/project/{pid}",
        ):
            for payload in (
                {"disclosure_types": DISCLOSURE_LIST},
                {"disclosures": DISCLOSURE_LIST},
                {"disclosures": {"types": DISCLOSURE_LIST}},
                {"disclosures": {"ai_content": True, "ai_content_code": True, "ai_content_assets": True, "ai_content_text": True}},
                {"disclosure_types": ["ai_content_code", "ai_content_assets", "ai_content_text"]},
            ):
                try:
                    code, _ = http_req(
                        base_url,
                        method="PATCH",
                        headers=patch_headers,
                        data=json.dumps(payload).encode("utf-8"),
                    )
                    # Verify whether it actually persisted!
                    _, chk_raw = http_req(base_url, headers=headers)
                    chk = json.loads(chk_raw)
                    saved = {k: chk[k] for k in chk.keys() if "disclos" in k.lower()}
                    if any(bool(v) for v in saved.values()):
                        print(f"SUCCESS structured disclosure via {base_url} payload={payload} -> saved={saved} (HTTP {code})")
                        structured_ok = True
                        break
                    else:
                        print(f"Accepted HTTP {code} at {base_url} payload={list(payload.keys())} but field unchanged: {saved}")
                except Exception as err:
                    print(f"Attempt {base_url} {list(payload.keys())} failed: {err}")
            if structured_ok:
                break

        # 2. Check dedicated disclosures sub-endpoint if not yet set
        if not structured_ok:
            for sub in (
                f"https://api.modrinth.com/v2/project/{pid}/disclosures",
                f"https://api.modrinth.com/v3/project/{pid}/disclosures",
            ):
                try:
                    _, sub_raw = http_req(sub, headers=headers)
                    print(f"GET {sub}: {sub_raw[:400]}")
                except Exception as err:
                    print(f"GET {sub} note: {err}")

        # 3. Append clear AI Disclosure note in Markdown body if not already present
        body = proj.get("body") or ""
        if "AI Disclosure" not in body:
            new_body = body.rstrip() + DISCLOSURE_NOTE
            code, _ = http_req(
                f"https://api.modrinth.com/v2/project/{pid}",
                method="PATCH",
                headers=patch_headers,
                data=json.dumps({"body": new_body}).encode("utf-8"),
            )
            print(f"Updated Markdown description with AI Disclosure note (HTTP {code}).")
        else:
            print("Markdown body already contains AI Disclosure note.")

        _, final_raw = http_req(f"https://api.modrinth.com/v2/project/{pid}", headers=headers)
        final_p = json.loads(final_raw)
        print(f"Final check {pid}: status={final_p.get('status')} | requested={final_p.get('requested_status')}")


if __name__ == "__main__":
    main()
