#!/usr/bin/env python3
"""
Enables Modrinth v3 structured AI disclosure (`type: "ai_content"`) on
Hollow Chime (MvIW1YQJ) and Echo Compass (UBgFWSJf), and verifies persistence.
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


def http_req(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} {method} {url}: {raw}") from e


def set_disclosures(pid, headers, json_headers):
    url = f"https://api.modrinth.com/v3/project/{pid}/disclosures"
    candidates = [
        {"set": [{"type": "ai_content", "parts": ["code", "assets", "text"]}]},
        {"set": [{"type": "ai_content", "code": True, "assets": True, "text": True}]},
        {"set": [{"type": "ai_content", "scopes": ["code", "assets", "text"]}]},
        {"set": [{"type": "ai_content", "content": ["code", "assets", "text"]}]},
        {"set": [{"type": "ai_content"}]},
    ]
    for payload in candidates:
        try:
            code, _ = http_req(url, method="PATCH", headers=json_headers, data=json.dumps(payload).encode("utf-8"))
            _, chk_raw = http_req(url, headers=headers)
            chk = json.loads(chk_raw)
            print(f"  [PATCH] HTTP {code} payload={payload} -> GET: {chk}")
            if chk.get("disclosures"):
                return chk
        except Exception as err:
            print(f"  [PATCH] payload={payload} -> {str(err)[:300]}")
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
        result = set_disclosures(pid, headers, json_headers)
        print(f"FINAL {label} ({pid}) disclosures: {json.dumps(result)}")


if __name__ == "__main__":
    main()
