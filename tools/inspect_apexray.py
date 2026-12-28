#!/usr/bin/env python3
"""
Read-only inspector for ApexRay (vtpTea8P) on Modrinth.
Fetches project metadata, thread messages/comments, notifications, and version file URLs.
"""
import json
import os
import sys
import urllib.error
import urllib.request

USER_AGENT = "apex-abhi/mod-inspector/1.0.0"
PROJECT_ID = "vtpTea8P"


def get_json(url, headers):
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", errors="replace"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        return e.code, {"error": raw[:600]}


def main():
    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token:
        print("ERROR: MODRINTH_TOKEN missing", file=sys.stderr)
        sys.exit(1)
    headers = {"Authorization": token, "User-Agent": USER_AGENT}

    code, proj = get_json(f"https://api.modrinth.com/v2/project/{PROJECT_ID}", headers)
    print(f"=== PROJECT ({code}) ===")
    for k in ("id", "slug", "title", "status", "requested_status", "description", "source_url", "issues_url", "thread_id", "moderator_message"):
        print(f"{k}: {proj.get(k)}")

    tid = proj.get("thread_id")
    if tid:
        tcode, thread = get_json(f"https://api.modrinth.com/v2/thread/{tid}", headers)
        print(f"\n=== THREAD {tid} ({tcode}) ===")
        print(json.dumps(thread, indent=2)[:4000])
        t3code, thread3 = get_json(f"https://api.modrinth.com/v3/thread/{tid}", headers)
        print(f"\n=== THREAD v3 {tid} ({t3code}) ===")
        print(json.dumps(thread3, indent=2)[:4000])

    # Also check v3 project + notifications
    _, user = get_json("https://api.modrinth.com/v2/user", headers)
    uid = user.get("id")
    if uid:
        ncode, notifs = get_json(f"https://api.modrinth.com/v2/user/{uid}/notifications", headers)
        print(f"\n=== NOTIFICATIONS ({ncode}) ===")
        if isinstance(notifs, list):
            for n in notifs[:15]:
                print(json.dumps(n)[:500])
        else:
            print(str(notifs)[:1000])

    vcode, versions = get_json(f"https://api.modrinth.com/v2/project/{PROJECT_ID}/version", headers)
    print(f"\n=== VERSIONS ({vcode}) ===")
    if isinstance(versions, list):
        for v in versions:
            files = [(f.get("filename"), f.get("url")) for f in v.get("files", [])]
            print(f"- {v.get('id')} | {v.get('version_number')} | {v.get('game_versions')} | {v.get('loaders')} | {files}")


if __name__ == "__main__":
    main()
