#!/usr/bin/env python3
"""
Enables Modrinth v3 structured AI disclosures on Hollow Chime (MvIW1YQJ) and
Echo Compass (UBgFWSJf), and verifies persistence via GET /v3/project/{id}/disclosures.
"""
import json
import os
import sys
import urllib.error
import urllib.request

USER_AGENT = "apex-abhi/mod-publisher/1.0.0 (disclosure-setter)"
TARGETS = [
    ("MvIW1YQJ", "Hollow Chime"),
    ("UBgFWSJf", "Echo Compass"),
]
AI_ITEMS = [
    {"type": "ai_content_code", "description": "Developed with AI pair-programming assistance."},
    {"type": "ai_content_assets", "description": "512x512 cover icon was generated with AI assistance."},
    {"type": "ai_content_text", "description": "Project description drafted with AI assistance."},
]
AI_TYPES = ["ai_content", "ai_content_code", "ai_content_assets", "ai_content_text"]
AI_TYPES_SUB = ["ai_content_code", "ai_content_assets", "ai_content_text"]


def http_req(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} {method} {url}: {raw}") from e


def try_set_disclosures(pid, headers, json_headers):
    url = f"https://api.modrinth.com/v3/project/{pid}/disclosures"
    # Candidate payloads matching Modrinth v3 disclosures route
    candidates = [
        ("PUT", {"disclosures": AI_ITEMS}),
        ("PATCH", {"disclosures": AI_ITEMS}),
        ("POST", {"disclosures": AI_ITEMS}),
        ("PUT", {"disclosures": AI_TYPES_SUB}),
        ("PATCH", {"disclosures": AI_TYPES_SUB}),
        ("PUT", {"disclosures": AI_TYPES}),
        ("POST", {"type": "ai_content_code", "description": "Developed with AI pair-programming assistance."}),
        ("PUT", {"disclosures": [{"type": "ai_content"}]}),
        ("PUT", AI_ITEMS),
        ("PUT", {"disclosure_types": AI_TYPES_SUB}),
    ]
    for method, body in candidates:
        try:
            code, resp = http_req(url, method=method, headers=json_headers, data=json.dumps(body).encode("utf-8"))
            _, chk_raw = http_req(url, headers=headers)
            chk = json.loads(chk_raw)
            print(f"  [{method}] HTTP {code} -> GET now: {chk}")
            if chk.get("disclosures"):
                return chk
        except Exception as err:
            print(f"  [{method}] {str(err)[:220]}")
    # If single-POST succeeded partially, also try adding the other types
    _, chk_raw = http_req(url, headers=headers)
    return json.loads(chk_raw)


def main():
    token = os.environ.get("MODRINTH_TOKEN", "").strip()
    if not token:
        print("ERROR: MODRINTH_TOKEN missing", file=sys.stderr)
        sys.exit(1)

    headers = {"Authorization": token, "User-Agent": USER_AGENT}
    json_headers = dict(headers)
    json_headers["Content-Type"] = "application/json"

    for pid, label in TARGETS:
        print(f"\n=== Setting AI Disclosures: {label} ({pid}) ===")
        result = try_set_disclosures(pid, headers, json_headers)
        print(f"FINAL {label} ({pid}) disclosures: {json.dumps(result)}")


if __name__ == "__main__":
    main()
