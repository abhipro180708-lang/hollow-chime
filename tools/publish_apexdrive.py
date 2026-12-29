#!/usr/bin/env python3
"""Publishes ApexDrive v1.1.0+mc26.1.2 to Modrinth (auto-create if allowed) and CurseForge (when ID provided)."""
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
import uuid

UA = "apex-abhi/apexdrive-publisher/1.1.0 (github-actions)"

SUMMARY = (
    "Transform mobs into 13 unique mob-shaped 3D vehicles using the Apex Saddle — "
    "each with its own Right-Click / V weapon or missile ability, Nitro Boost, Fuel & Reverse Transform!"
)

DESCRIPTION = """# ApexDrive

**Turn any mob into an armed, mob-shaped 3D ride!**

**ApexDrive** is an original **mob-to-vehicle transformation & combat mod** for Minecraft **26.1–26.1.2 (Fabric)** by **Apex Abhi**. Right-click almost any non-boss living mob with the **Apex Saddle** to morph it into one of **13 distinct mob-shaped 3D vehicles** — each equipped with its own **unique weapon / missile ability** fired with **Right-Click** (even empty-handed!) or **`V`**.

All vehicle explosions deal **safe zero-block-griefing AoE damage**, so your base stays intact!

---

### 13 Mob-Shaped 3D Vehicles & Unique Weapons

| Mob | Vehicle | Right-Click / `V` Weapon |
|---|---|---|
| **Creeper** | **TNT Mortar Truck** | **TNT Cluster Mortar** (arching shell splits into 3 safe sub-blasts!) |
| **Spider / Cave Spider** | **Mech Walker** | **Venom Web-Missiles** (twin missiles, Poison + Slowness) |
| **Wolf / Fox / Cat / Ocelot** | **Turbo Fang Trike** | **Fang-Lock Volley** (3-rocket fan spread) |
| **Slime / Magma Cube** | **Bounce Tank** | **Seismic Bounce Slam** (leaping shockwave AoE) |
| **Skeleton / Stray / Bogged / Wither Skeleton** | **Bone Chopper** | **Bone Ballista** (rapid piercing bolt) |
| **Iron/Snow Golem, Zombie, Villager, Piglin** | **Heavy Mech** | **Shoulder Rockets** (dual heavy rockets + ramming!) |
| **Horse / Donkey / Mule / Camel / Llama** | **Turbo Buggy** | **Twin Spark Rockets** |
| **Pig / Hoglin / Zoglin / Rabbit / Armadillo** | **Drift Go-Kart** | **Turbo Fireball** (arching fireball + mini speed boost) |
| **Chicken / Parrot / Bat / Bee / Allay / Vex** | **Aero Biplane** | **Wing Autocannon** (rapid twin wing lasers + flight) |
| **Squid / Dolphin / Turtle / Axolotl / Fish** | **Hydro Speedboat** | **Depth Torpedo** (water gliding + Water Breathing) |
| **Cow / Mooshroom / Ravager / Sniffer / Bear / Panda** | **Iron Tank** | **Siege Shell** (80 HP, heavy recoil cannon + ramming) |
| **Blaze / Phantom / Strider / Ghast / Shulker / Breeze / Enderman** | **Plasma Hover-Bike** | **Homing Plasma Missile** (smart-homing + fireproof hover flight!) |
| **Any other non-boss mob** | **Pocket Rover** | **Pulse Blaster** |

---

### Controls (PC & Mobile Zalith / PojavLauncher Friendly)
- **Apex Saddle + Right-Click Mob** → Transform into vehicle
- **Right-Click** *(even empty-handed)* or **`V`** → **Fire Weapon / Missile**
- **`G`** or **Sprint** → Nitro Boost
- **Shift + Right-Click** *(empty hand or Apex Wrench)* → **Reverse Transform** back into the exact original mob (HP, name & NBT saved!) and return your Apex Saddle
- **Refuel:** Right-click with Coal/Charcoal (`+25%`), Coal Block (`+90%`), Redstone (`+15%` + shorter Nitro cooldown), or Blaze Powder (`+40%` + instant Nitro reset)
- **Repair:** Right-click with Iron Ingot (`+20 HP`) or Apex Wrench (`+15 HP` + stats)

---

### Crafting Recipes
- **Apex Saddle:** `Copper / Iron / Copper` + `Leather / Redstone / Leather` + `Iron / Amethyst / Iron` *(or shapeless: Vanilla Saddle + Redstone + Amethyst Shard + Copper Ingot)*
- **Apex Wrench:** Vertical `Copper / Iron / Redstone`

### Utility Commands
- `/apexdrive give` — Gives Apex Saddle + Apex Wrench (OP)
- `/apexdrive spawn <type>` — Spawns any of the 13 vehicles directly (OP)
- `/apexdrive refuel` — Refuels & repairs the vehicle you're riding (OP)
- `/apexdrive info` — Shows current vehicle stats

---

### Transparency & AI Disclosure
This project used AI assistance for code scaffolding, generated icon artwork (`assets/apexdrive/icon.png`), texture/audio generation scripts, and description text.
"""

CHANGELOG = """### ApexDrive v1.1.0 (Fabric 26.1–26.1.2)
- Expanded from 7 to **13 distinct mob-shaped 3D vehicles** (Creeper, Spider, Wolf, Slime, Skeleton, Golem, Buggy, Kart, Biplane, Hydro, Tank, Hover, Rover).
- Added **unique Right-Click / `V` weapons & missiles** for every vehicle with smart homing (Hover), cluster mortar (Creeper), venom missiles (Spider), seismic slam (Slime), and zero block-griefing blasts.
- Added **4 new weapon `.ogg` sound effects** (10 total) and **6 new 64×64 entity textures** (13 total).
- Updated actionbar HUD to show **Fuel | Speed | Nitro | Weapon cooldown**.
- Added 12-tick mount safety delay so mounting doesn't accidentally fire a shot.
"""


def enc(fields, files):
    b = f"----ApexDrive{uuid.uuid4().hex}"
    out = bytearray()
    for k, v in fields:
        out.extend(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
    for k, fn, data, ct in files:
        ct = ct or mimetypes.guess_type(fn)[0] or "application/octet-stream"
        out.extend(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"; filename=\"{fn}\"\r\nContent-Type: {ct}\r\n\r\n".encode("utf-8"))
        out.extend(data)
        out.extend(b"\r\n")
    out.extend(f"--{b}--\r\n".encode("utf-8"))
    return bytes(out), f"multipart/form-data; boundary={b}"


def req(url, method="GET", headers=None, data=None):
    r = urllib.request.Request(url, data=data, headers=headers or {"User-Agent": UA}, method=method)
    try:
        with urllib.request.urlopen(r, timeout=90) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")


def main():
    mr_token = os.environ.get("MODRINTH_TOKEN", "").strip()
    cf_token = os.environ.get("CURSEFORGE_TOKEN", "").strip()
    mr_id = os.environ.get("MODRINTH_PROJECT_ID", "").strip()
    cf_id = os.environ.get("CURSEFORGE_PROJECT_ID", "").strip()
    jar_path = os.environ.get("APEXDRIVE_JAR", "").strip()
    icon_path = "apexdrive-26/src/main/resources/assets/apexdrive/icon.png"

    if not jar_path or not os.path.isfile(jar_path):
        raise RuntimeError(f"Missing JAR: {jar_path}")
    jar_bytes = open(jar_path, "rb").read()
    icon_bytes = open(icon_path, "rb").read() if os.path.isfile(icon_path) else b""

    # --- MODRINTH ---
    if mr_token:
        mr_h = {"Authorization": mr_token, "User-Agent": UA}
        if not mr_id:
            code, uraw = req("https://api.modrinth.com/v2/user", headers=mr_h)
            print(f"[MR-USER] HTTP {code}")
            if code == 200:
                uid = json.loads(uraw)["id"]
                code2, praw = req(f"https://api.modrinth.com/v2/user/{uid}/projects", headers=mr_h)
                if code2 == 200:
                    projs = json.loads(praw)
                    print("[MR-EXISTING]", [(p.get("slug"), p.get("id"), p.get("status")) for p in projs])
                    for p in projs:
                        mod_msg = p.get("moderator_message") or {}
                        if p.get("status") in ("rejected", "withheld", "archived") or mod_msg:
                            print(f"[MR-DETAIL] {p.get('slug')} ({p.get('id')}) status={p.get('status')} thread={p.get('thread_id')} msg={json.dumps(mod_msg)}")
                            tid = p.get("thread_id")
                            if tid:
                                tc, traw = req(f"https://api.modrinth.com/v2/thread/{tid}", headers=mr_h)
                                if tc == 200:
                                    msgs = json.loads(traw).get("messages", [])
                                    for m in msgs[-3:]:
                                        body_txt = (m.get("body") or {}).get("body", "") if isinstance(m.get("body"), dict) else str(m.get("body"))
                                        print(f"[MR-THREAD] {p.get('slug')}: {body_txt[:350]}")
                        if p.get("slug", "").lower() in ("apexdrive", "apex-drive") or "apexdrive" in p.get("title", "").lower():
                            mr_id = p["id"]
        if not mr_id:
            for slug_try in ("apexdrive", "apex-drive", "apexdrive-vehicles"):
                pdata = {
                    "slug": slug_try,
                    "title": "ApexDrive",
                    "description": SUMMARY,
                    "categories": ["transportation", "mobs", "equipment"],
                    "client_side": "required",
                    "server_side": "required",
                    "body": DESCRIPTION,
                    "status": "draft",
                    "license_id": "MIT",
                    "project_type": "mod",
                    "initial_versions": [],
                    "is_draft": True,
                }
                files = [("icon", "icon.png", icon_bytes, "image/png")] if icon_bytes else []
                body, ct = enc([("data", json.dumps(pdata))], files)
                rh = dict(mr_h); rh["Content-Type"] = ct
                code, resp = req("https://api.modrinth.com/v2/project", method="POST", headers=rh, data=body)
                print(f"[MR-CREATE] slug={slug_try} -> HTTP {code}")
                if code in (200, 201):
                    mr_id = json.loads(resp)["id"]
                    print(f"[MR-CREATED] id={mr_id} slug={slug_try}")
                    break
                else:
                    print(f"[MR-CREATE-ERR] {resp[:400]}")
                    if code in (401, 403):
                        print("[MR-NEED-USER] Token cannot create projects; create ApexDrive on Modrinth manually and send project ID.")
                        break

        if mr_id:
            # Check existing versions
            code, vraw = req(f"https://api.modrinth.com/v2/project/{mr_id}/version", headers=mr_h)
            existing = {v["version_number"]: v["id"] for v in json.loads(vraw)} if code == 200 else {}
            vnum = "1.1.0+mc26.1.2"
            if vnum in existing:
                print(f"[MR-SKIP] {vnum} already uploaded ({existing[vnum]})")
            else:
                vdata = {
                    "name": "ApexDrive 1.1.0 (Fabric 26.1–26.1.2)",
                    "version_number": vnum,
                    "changelog": CHANGELOG,
                    "dependencies": [{"project_id": "P7dR8mSH", "dependency_type": "required"}],
                    "game_versions": ["26.1", "26.1.1", "26.1.2"],
                    "version_type": "release",
                    "loaders": ["fabric"],
                    "featured": True,
                    "project_id": mr_id,
                    "file_parts": ["file"],
                    "primary_file": "file",
                }
                body, ct = enc([("data", json.dumps(vdata))], [("file", os.path.basename(jar_path), jar_bytes, "application/java-archive")])
                rh = dict(mr_h); rh["Content-Type"] = ct
                code, resp = req("https://api.modrinth.com/v2/version", method="POST", headers=rh, data=body)
                print(f"[MR-UPLOAD] HTTP {code}: {resp[:300]}")

            # Set honest AI disclosure ON
            ph = dict(mr_h); ph["Content-Type"] = "application/json"
            dc, dresp = req(
                f"https://api.modrinth.com/v3/project/{mr_id}/disclosures",
                method="PATCH",
                headers=ph,
                data=json.dumps({"set": [{"type": "ai_content", "uses": ["code", "assets", "text"]}], "remove": []}).encode("utf-8"),
            )
            print(f"[MR-DISCLOSURE] {mr_id}: HTTP {dc}")

            # Attempt to submit for review (move out of draft)
            sc, sresp = req(
                f"https://api.modrinth.com/v2/project/{mr_id}",
                method="PATCH",
                headers=ph,
                data=json.dumps({"status": "processing"}).encode("utf-8"),
            )
            print(f"[MR-SUBMIT] {mr_id}: HTTP {sc} {sresp[:200]}")

    # --- CURSEFORGE ---
    if cf_token and cf_id:
        cf_h = {"X-Api-Token": cf_token, "User-Agent": UA}
        _, tr = req("https://minecraft.curseforge.com/api/game/version-types", headers=cf_h)
        vtypes = json.loads(tr)
        _, vr = req("https://minecraft.curseforge.com/api/game/versions", headers=cf_h)
        allv = json.loads(vr)
        mc_t = {t["id"] for t in vtypes if str(t.get("slug", "")).startswith("minecraft")}
        ld_t = {t["id"] for t in vtypes if t.get("slug") == "modloader"}
        jv_t = {t["id"] for t in vtypes if t.get("slug") == "java"}
        en_t = {t["id"] for t in vtypes if t.get("slug") == "environment"}
        ids, matched = [], []
        for e in allv:
            n, tid = e.get("name"), e.get("gameVersionTypeID")
            if n in ("26.1", "26.1.1", "26.1.2") and tid in mc_t:
                ids.append(e["id"]); matched.append((n, e["id"]))
            elif n == "Fabric" and tid in ld_t:
                ids.append(e["id"])
            elif n == "Java 25" and tid in jv_t:
                ids.append(e["id"])
            elif n in ("Client", "Server") and tid in en_t:
                ids.append(e["id"])
        meta = {
            "changelog": CHANGELOG,
            "changelogType": "markdown",
            "displayName": "ApexDrive 1.1.0 (Fabric 26.1–26.1.2)",
            "gameVersions": sorted(set(ids)),
            "releaseType": "release",
            "relations": {"projects": [{"slug": "fabric-api", "type": "requiredDependency"}]},
        }
        body, ct = enc([("metadata", json.dumps(meta))], [("file", os.path.basename(jar_path), jar_bytes, "application/java-archive")])
        code, resp = req(f"https://minecraft.curseforge.com/api/projects/{cf_id}/upload-file", method="POST",
                         headers={"X-Api-Token": cf_token, "Content-Type": ct, "User-Agent": UA}, data=body)
        print(f"[CF-UPLOAD] HTTP {code} MC={matched}: {resp[:300]}")
    else:
        print("[CF-NEED-USER] CurseForge has no API to create a brand-new project. Create ApexDrive on authors.curseforge.com and share the project ID.")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print(f"ERROR: {ex}", file=sys.stderr)
        sys.exit(1)
