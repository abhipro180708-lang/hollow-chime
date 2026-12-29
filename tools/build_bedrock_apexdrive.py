#!/usr/bin/env python3
"""Build ApexDrive Bedrock v1.0.0 (.mcaddon = BP + RP).
Includes:
- ALL 13 mob-shaped 3D Bedrock vehicle geometries parsed directly from ApexVehicleModels.java
- ALL 13 original 64x64 textures + apex_saddle.png & apex_wrench.png
- ALL 10 original .ogg sounds + sound_definitions.json
- 13 custom rideable vehicle entities (apexdrive:buggy .. apexdrive:rover)
- Custom items: apexdrive:apex_saddle, apexdrive:apex_wrench + matching recipes
- Full Script API (@minecraft/server 1.14.0): mob->vehicle transform, Apex Wrench repair/revert,
  all 13 unique right-click weapon/missile abilities (zero block-griefing!), Nitro Boost, flight lift
- Crisp procedural pixel-art pack_icon.png (256x256), avatar_512.png (512x512), preview PNG
"""
import json
import math
import re
import zipfile
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path("/home/antigravity/hollow-chime")
ASSETS = REPO / "apexdrive-264/src/main/resources/assets/apexdrive"
MODELS_JAVA = REPO / "apexdrive-264/src/main/java/dev/apexdrive/client/model/ApexVehicleModels.java"
OUT_DIR = REPO / "bedrock/apexdrive"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PACK_PATH = OUT_DIR / "ApexDrive-Bedrock-1.0.0.mcaddon"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

BP_HEADER_UUID = "6d1f4e82-9a3c-4b75-8e21-0c5a7d9b6031"
BP_DATA_UUID = "2b8a9c41-6e05-4f32-a7d4-1e9c3b5a6032"
BP_SCRIPT_UUID = "8e3d7a15-4c92-4b68-9f03-2a6d8c4e6033"
RP_HEADER_UUID = "4a7c2b90-1f58-4d36-b2e7-3c8a5f1d6034"
RP_RES_UUID = "f5b1e6d4-3a29-4c87-8d14-7e0b9c2f6035"

# id, displayName, baseSpeed, maxHealth, seatY, canFly, canWater, canLava, cooldownTicks, weaponName, eggBase, eggOver
VEHICLES = [
    ("buggy", "Equine Trail Buggy", 0.34, 40, 0.95, False, False, False, 20, "Twin Spark Rockets", "#8D5B34", "#FF8A33"),
    ("kart", "Razorback Drift Kart", 0.38, 34, 0.72, False, False, False, 22, "Turbo Fireball", "#E5989B", "#FF5733"),
    ("biplane", "Skyfeather Biplane", 0.36, 34, 1.05, True, False, False, 6, "Wing Autocannon", "#F4F1EA", "#E63946"),
    ("hydro", "Tidalfin Jetboat", 0.25, 38, 0.85, False, True, False, 24, "Depth Torpedo", "#1D7874", "#67E8F9"),
    ("tank", "Ironhorn Siege Tank", 0.23, 80, 1.25, False, False, False, 36, "Siege Shell", "#4A5759", "#B8C4C2"),
    ("hover", "Netherwing Plasma Jet", 0.38, 44, 0.98, True, True, True, 28, "Homing Plasma Missile", "#2B2D42", "#C77DFF"),
    ("creeper", "Blastcore Mortar Truck", 0.28, 48, 1.15, False, False, False, 40, "TNT Cluster Mortar", "#2E933C", "#FFEA00"),
    ("spider", "Arachno Mech-Walker", 0.35, 42, 0.92, False, False, False, 18, "Venom Web-Missiles", "#2D2A32", "#EF233C"),
    ("wolf", "Fangstrike ATV", 0.39, 38, 0.86, False, False, False, 20, "Fang-Lock Volley", "#CFCFEA", "#E63946"),
    ("slime", "Bouncetank Pod", 0.30, 44, 1.12, False, True, False, 32, "Seismic Bounce Slam", "#57CC99", "#80ED99"),
    ("skeleton", "Boneballista Trike", 0.33, 36, 0.92, False, False, False, 8, "Bone Ballista", "#E5E5E5", "#6C757D"),
    ("golem", "Colossus Mech-Rig", 0.24, 72, 1.32, False, False, False, 30, "Shoulder Rockets", "#B7B7A4", "#E63946"),
    ("rover", "Pocket Rover", 0.31, 36, 0.90, False, False, False, 10, "Pulse Blaster", "#3A86FF", "#FFBE0B"),
]

SOUNDS = [
    "transform_in", "transform_out", "nitro_boost", "engine_hum",
    "wrench_clank", "refuel", "missile_launch", "cannon_boom",
    "plasma_fire", "rapid_shot",
]


def png_bytes(im):
    buf = BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def java_bone_to_bedrock(name, boxes, px, py, pz, rx=0.0, ry=0.0, rz=0.0):
    # Java entity origin has Y=24 at ground, Y increases downward.
    # Bedrock has Y=0 at ground, Y increases upward: by = 24 - (py + oy + sy)
    cubes = []
    for u, v, ox, oy, oz, sx, sy, sz in boxes:
        cubes.append({
            "origin": [round(px + ox, 3), round(24.0 - (py + oy + sy), 3), round(pz + oz, 3)],
            "size": [round(sx, 3), round(sy, 3), round(sz, 3)],
            "uv": [int(u), int(v)],
        })
    bone = {
        "name": name,
        "pivot": [round(px, 3), round(24.0 - py, 3), round(pz, 3)],
        "cubes": cubes,
    }
    if abs(rx) > 1e-4 or abs(ry) > 1e-4 or abs(rz) > 1e-4:
        bone["rotation"] = [
            round(math.degrees(-rx), 2),
            round(math.degrees(-ry), 2),
            round(math.degrees(rz), 2),
        ]
    return bone


def parse_all_geometries():
    src = MODELS_JAVA.read_text()
    geos = {}
    for vid, *_ in VEHICLES:
        fn_name = "build" + vid.capitalize()
        m = re.search(rf"private static LayerDefinition {fn_name}\(\)\s*\{{(.*?)\n\s*return LayerDefinition", src, re.S)
        if not m:
            raise ValueError(f"Could not find {fn_name} in ApexVehicleModels.java")
        body = m.group(1)
        bones = []

        # Parse addWheel(r, "name", x, y, z, w, h, d);
        for wm in re.finditer(r'addWheel\(\s*r\s*,\s*"([^"]+)"\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*\)', body):
            nm = wm.group(1)
            x, y, z, w, h, d = [float(wm.group(i)) for i in range(2, 8)]
            bones.append(java_bone_to_bedrock(nm, [(0, 32, -w / 2, -h / 2, -d / 2, w, h, d)], x, y, z))

        # Parse Spider loop legs explicitly if present
        if vid == "spider":
            for i in range(3):
                z = -8.0 + i * 8.0
                bones.append(java_bone_to_bedrock(f"leg_l{i+1}", [(0, 32, -16, -1, -1.5, 16, 3, 3)], -8.0, 16.0, z, 0, 0, -0.36))
                bones.append(java_bone_to_bedrock(f"leg_r{i+1}", [(0, 32, 0, -1, -1.5, 16, 3, 3)], 8.0, 16.0, z, 0, 0, 0.36))

        # Parse standard r.addOrReplaceChild("name", CubeListBuilder.create()..., PartPose.offset[AndRotation](...))
        for cm in re.finditer(r'r\.addOrReplaceChild\(\s*"([^"]+)"\s*,\s*CubeListBuilder\.create\(\)(.*?),\s*PartPose\.(offset(?:AndRotation)?)\(([^)]+)\)\s*\)', body, re.S):
            nm = cm.group(1)
            if nm.startswith("leg_l") or nm.startswith("leg_r"):
                continue
            cube_expr = cm.group(2)
            pose_kind = cm.group(3)
            pose_vals = [float(x.strip().rstrip("f")) for x in cm.group(4).split(",")]
            px, py, pz = pose_vals[0], pose_vals[1], pose_vals[2]
            rx, ry, rz = (pose_vals[3], pose_vals[4], pose_vals[5]) if pose_kind == "offsetAndRotation" else (0.0, 0.0, 0.0)
            boxes = []
            for bm in re.finditer(r'\.texOffs\(\s*(\d+)\s*,\s*(\d+)\s*\)\.addBox\(\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*,\s*([-\d.]+)f\s*\)', cube_expr):
                boxes.append(tuple(float(bm.group(i)) for i in range(1, 9)))
            if boxes:
                bones.append(java_bone_to_bedrock(nm, boxes, px, py, pz, rx, ry, rz))

        geos[vid] = {
            "format_version": "1.12.0",
            "minecraft:geometry": [
                {
                    "description": {
                        "identifier": f"geometry.apexdrive.{vid}",
                        "texture_width": 64,
                        "texture_height": 64,
                        "visible_bounds_width": 4,
                        "visible_bounds_height": 3,
                        "visible_bounds_offset": [0, 1.5, 0],
                    },
                    "bones": bones,
                }
            ],
        }
    return geos


def make_pack_icon(size=256):
    g = 32
    im = Image.new("RGBA", (g, g), (14, 16, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, g - 1, g - 1], outline=(255, 118, 36, 255), width=2)
    # Checkered racing stripe bottom
    for x in range(2, g - 2, 2):
        c = (240, 244, 252, 255) if (x // 2) % 2 == 0 else (34, 38, 52, 255)
        d.rectangle([x, 26, x + 1, 27], fill=c)
    # Armored vehicle silhouette (orange/steel mech buggy)
    d.rectangle([5, 15, 26, 21], fill=(224, 92, 28, 255), outline=(255, 185, 88, 255))
    d.rectangle([9, 10, 20, 15], fill=(60, 74, 98, 255), outline=(120, 225, 255, 255))
    # Windshield glow
    d.rectangle([16, 11, 19, 14], fill=(90, 238, 255, 255))
    # Twin missile barrel + flame jet
    d.rectangle([22, 12, 27, 14], fill=(195, 205, 220, 255))
    d.rectangle([28, 12, 30, 14], fill=(255, 235, 80, 255))
    d.rectangle([2, 18, 4, 20], fill=(0, 225, 255, 255))
    # Wheels
    for wx in (6, 20):
        d.ellipse([wx, 19, wx + 5, 24], fill=(24, 26, 32, 255), outline=(160, 175, 195, 255))
        d.rectangle([wx + 2, 21, wx + 3, 22], fill=(255, 165, 60, 255))
    return im.resize((size, size), Image.NEAREST)


def make_preview(out_path):
    W, H = 960, 540
    im = Image.new("RGBA", (W, H), (13, 15, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 92], fill=(24, 26, 38, 255))
    d.line([(0, 92), (W, 92)], fill=(255, 118, 36, 255), width=3)
    f_title = ImageFont.truetype(FONT_BOLD, 34)
    f_sub = ImageFont.truetype(FONT_BOLD, 16)
    f_lbl = ImageFont.truetype(FONT_MONO, 13)
    f_note = ImageFont.truetype(FONT_BOLD, 14)

    im.paste(make_pack_icon(68), (24, 12))
    d.text((108, 18), "APEXDRIVE BEDROCK v1.0.0", font=f_title, fill=(250, 245, 238, 255))
    d.text((108, 58), "13 Mob-Shaped 3D Armed Vehicles (.mcaddon = BP + RP)  -  Weapons, Missiles & Nitro", font=f_sub, fill=(255, 175, 78, 255))

    # Grid of key items + vehicle texture badges
    sad = Image.open(ASSETS / "textures/item/apex_saddle.png").convert("RGBA").resize((76, 76), Image.NEAREST)
    wre = Image.open(ASSETS / "textures/item/apex_wrench.png").convert("RGBA").resize((76, 76), Image.NEAREST)
    d.rounded_rectangle([40, 116, 468, 224], radius=10, fill=(22, 26, 38, 255), outline=(255, 118, 36, 255), width=2)
    im.paste(sad, (58, 132), sad)
    d.text((152, 136), "APEX SADDLE", font=f_sub, fill=(255, 195, 96, 255))
    d.text((152, 162), "Interact mob -> Transform!", font=f_note, fill=(225, 230, 240, 255))
    d.text((152, 186), "Use while riding -> Fire Weapon", font=f_note, fill=(100, 230, 255, 255))

    d.rounded_rectangle([492, 116, 920, 224], radius=10, fill=(22, 26, 38, 255), outline=(0, 215, 255, 255), width=2)
    im.paste(wre, (510, 132), wre)
    d.text((604, 136), "APEX WRENCH", font=f_sub, fill=(100, 230, 255, 255))
    d.text((604, 162), "Use on vehicle -> Repair / Nitro", font=f_note, fill=(225, 230, 240, 255))
    d.text((604, 186), "Sneak + Use -> Revert to mob", font=f_note, fill=(255, 185, 100, 255))

    # All 13 vehicles compact matrix
    d.rounded_rectangle([40, 246, 920, 488], radius=12, fill=(19, 22, 34, 255), outline=(72, 82, 112, 255), width=2)
    d.text((58, 260), "ALL 13 MOB-SHAPED 3D VEHICLES (REAL BEDROCK GEOMETRY + UNIQUE WEAPONS)", font=f_lbl, fill=(255, 185, 88, 255))
    f_mat = ImageFont.truetype(FONT_MONO, 12)
    for i, (vid, name, spd, hp, seat, fly, wat, lava, cd, wpn, c1, c2) in enumerate(VEHICLES):
        col = i % 3
        row = i // 3
        x = 56 + col * 284
        y = 290 + row * 38
        # Small color swatch + name
        d.rounded_rectangle([x, y, x + 18, y + 18], radius=4, fill=c1, outline=c2, width=2)
        tag = " [AIR]" if fly else (" [SEA]" if wat else "")
        short_wpn = wpn.replace("Homing Plasma Missile", "Plasma Missile")
        d.text((x + 25, y + 2), f"{vid.upper()}: {short_wpn}{tag}", font=f_mat, fill=(230, 238, 250, 255))

    d.text((40, 504), "10 Original .ogg Sounds  -  Zero Block-Griefing Explosions  -  By Apex Abhi  -  Script API v1.14.0", font=f_note, fill=(155, 168, 192, 255))
    im.save(out_path)


MAIN_JS = r'''import { world, system } from "@minecraft/server";

const BLOCKED = new Set([
  "minecraft:player", "minecraft:ender_dragon", "minecraft:wither",
  "minecraft:warden", "minecraft:elder_guardian", "minecraft:armor_stand"
]);

const VEHICLE_STATS = {
  buggy:    { name: "Equine Trail Buggy",     weapon: "Twin Spark Rockets",    cd: 20, dmg: 8,  sound: "apexdrive.missile_launch", speed: 1.8, kind: "rocket" },
  kart:     { name: "Razorback Drift Kart",   weapon: "Turbo Fireball",        cd: 22, dmg: 9,  sound: "apexdrive.cannon_boom",    speed: 1.6, kind: "fire" },
  biplane:  { name: "Skyfeather Biplane",     weapon: "Wing Autocannon",       cd: 6,  dmg: 4,  sound: "apexdrive.rapid_shot",     speed: 2.3, kind: "bullet" },
  hydro:    { name: "Tidalfin Jetboat",       weapon: "Depth Torpedo",         cd: 24, dmg: 10, sound: "apexdrive.missile_launch", speed: 1.7, kind: "torpedo" },
  tank:     { name: "Ironhorn Siege Tank",    weapon: "Siege Shell",           cd: 36, dmg: 16, sound: "apexdrive.cannon_boom",    speed: 1.5, kind: "shell" },
  hover:    { name: "Netherwing Plasma Jet",  weapon: "Homing Plasma Missile", cd: 28, dmg: 12, sound: "apexdrive.plasma_fire",    speed: 2.0, kind: "plasma" },
  creeper:  { name: "Blastcore Mortar Truck", weapon: "TNT Cluster Mortar",    cd: 40, dmg: 15, sound: "apexdrive.cannon_boom",    speed: 1.3, kind: "mortar" },
  spider:   { name: "Arachno Mech-Walker",    weapon: "Venom Web-Missiles",    cd: 18, dmg: 7,  sound: "apexdrive.plasma_fire",    speed: 1.8, kind: "venom" },
  wolf:     { name: "Fangstrike ATV",         weapon: "Fang-Lock Volley",      cd: 20, dmg: 8,  sound: "apexdrive.rapid_shot",     speed: 2.0, kind: "fang" },
  slime:    { name: "Bouncetank Pod",         weapon: "Seismic Bounce Slam",   cd: 32, dmg: 11, sound: "apexdrive.cannon_boom",    speed: 0.0, kind: "slam" },
  skeleton: { name: "Boneballista Trike",     weapon: "Bone Ballista",         cd: 8,  dmg: 6,  sound: "apexdrive.rapid_shot",     speed: 2.2, kind: "arrow" },
  golem:    { name: "Colossus Mech-Rig",      weapon: "Shoulder Rockets",      cd: 30, dmg: 14, sound: "apexdrive.missile_launch", speed: 1.6, kind: "rocket" },
  rover:    { name: "Pocket Rover",           weapon: "Pulse Blaster",         cd: 10, dmg: 6,  sound: "apexdrive.plasma_fire",    speed: 2.0, kind: "plasma" }
};

function mapMobToVehicle(typeId) {
  const t = typeId.replace("minecraft:", "");
  if (t === "creeper") return "creeper";
  if (t === "spider" || t === "cave_spider") return "spider";
  if (["wolf", "fox", "cat", "ocelot"].includes(t)) return "wolf";
  if (t === "slime" || t === "magma_cube") return "slime";
  if (["skeleton", "stray", "bogged", "wither_skeleton"].includes(t)) return "skeleton";
  if (["iron_golem", "snow_golem", "zombie", "husk", "drowned", "villager", "wandering_trader", "witch", "piglin", "piglin_brute"].includes(t)) return "golem";
  if (["horse", "donkey", "mule", "camel", "llama", "trader_llama", "skeleton_horse", "zombie_horse"].includes(t)) return "buggy";
  if (["pig", "hoglin", "zoglin", "rabbit", "armadillo"].includes(t)) return "kart";
  if (["chicken", "parrot", "bat", "bee", "allay", "vex"].includes(t)) return "biplane";
  if (["squid", "glow_squid", "dolphin", "turtle", "axolotl", "cod", "salmon", "pufferfish", "tropical_fish", "guardian"].includes(t)) return "hydro";
  if (["cow", "mooshroom", "ravager", "sniffer", "polar_bear", "panda"].includes(t)) return "tank";
  if (["phantom", "blaze", "ghast", "strider", "shulker", "breeze", "enderman"].includes(t)) return "hover";
  return "rover";
}

function getVehicleId(ent) {
  if (!ent || !ent.typeId.startsWith("apexdrive:")) return null;
  const id = ent.typeId.slice("apexdrive:".length);
  return VEHICLE_STATS[id] ? id : null;
}

function safePlay(player, soundId, vol = 0.9, pitch = 1.0) {
  try { player.playSound(soundId, { volume: vol, pitch }); } catch {}
}

function getRidingVehicle(player) {
  try {
    const ride = player.getComponent("minecraft:riding")?.entityRidingOn;
    if (ride && getVehicleId(ride)) return ride;
  } catch {}
  return null;
}

const cooldowns = new Map();

function fireWeapon(player, vehicle, vid) {
  const st = VEHICLE_STATS[vid];
  const now = system.currentTick;
  if ((cooldowns.get(player.id) || 0) > now) return;
  cooldowns.set(player.id, now + st.cd);
  safePlay(player, st.sound, 0.95, 0.95 + Math.random() * 0.15);

  const dim = player.dimension;
  const head = player.getHeadLocation();
  const dir = player.getViewDirection();

  if (st.kind === "slam") {
    // Seismic Bounce Slam shockwave around slime pod (no block break!)
    vehicle.applyImpulse({ x: 0, y: 0.65, z: 0 });
    try { dim.spawnParticle("minecraft:explosion_manual", vehicle.location); } catch {}
    const targets = dim.getEntities({ location: vehicle.location, maxDistance: 6.5, excludeTypes: ["minecraft:player", "minecraft:item"] });
    let hits = 0;
    for (const t of targets) {
      if (t.id === vehicle.id || getVehicleId(t)) continue;
      try {
        t.applyDamage(st.dmg, { damagingEntity: player });
        const dx = t.location.x - vehicle.location.x;
        const dz = t.location.z - vehicle.location.z;
        const d = Math.max(0.2, Math.hypot(dx, dz));
        t.applyImpulse({ x: (dx / d) * 0.9, y: 0.45, z: (dz / d) * 0.9 });
        hits++;
      } catch {}
    }
    player.onScreenDisplay.setActionBar(`§a§l${st.weapon}! §7(${hits} hit${hits === 1 ? "" : "s"})`);
    return;
  }

  // Zero-griefing raycasted projectile arc (works reliably on every Bedrock version)
  const particleMap = {
    rocket: "minecraft:basic_flame_particle",
    fire: "minecraft:lava_particle",
    bullet: "minecraft:crit",
    torpedo: "minecraft:basic_bubble_particle",
    shell: "minecraft:large_explosion",
    plasma: "minecraft:endrod",
    mortar: "minecraft:explosion_manual",
    venom: "minecraft:witchspell",
    fang: "minecraft:crit",
    arrow: "minecraft:crit"
  };
  const pId = particleMap[st.kind] || "minecraft:basic_flame_particle";
  const maxDist = st.kind === "shell" || st.kind === "mortar" ? 28 : 22;
  let impact = null;

  for (let dist = 2.0; dist <= maxDist; dist += 1.2) {
    const pt = { x: head.x + dir.x * dist, y: head.y + dir.y * dist, z: head.z + dir.z * dist };
    try { dim.spawnParticle(pId, pt); } catch {}
    const hits = dim.getEntities({ location: pt, maxDistance: 1.9, excludeTypes: ["minecraft:player", "minecraft:item"] });
    const mob = hits.find(e => e.id !== vehicle.id && !getVehicleId(e));
    if (mob) { impact = { pt, mob }; break; }
    try {
      const blk = dim.getBlock({ x: Math.floor(pt.x), y: Math.floor(pt.y), z: Math.floor(pt.z) });
      if (blk && !blk.isAir && !blk.isLiquid) { impact = { pt, mob: null }; break; }
    } catch {}
  }

  if (impact) {
    const aoer = st.kind === "shell" || st.kind === "mortar" ? 4.2 : st.kind === "rocket" || st.kind === "plasma" || st.kind === "torpedo" ? 2.8 : 1.5;
    if (aoer > 2.0) {
      try { dim.spawnParticle("minecraft:large_explosion", impact.pt); } catch {}
      safePlay(player, "apexdrive.cannon_boom", 0.7, 1.15);
    }
    const victims = dim.getEntities({ location: impact.pt, maxDistance: aoer, excludeTypes: ["minecraft:player", "minecraft:item"] });
    for (const v of victims) {
      if (v.id === vehicle.id || getVehicleId(v)) continue;
      try {
        v.applyDamage(st.dmg, { damagingEntity: player });
        if (st.kind === "venom") v.addEffect("poison", 100, { amplifier: 1 });
        if (st.kind === "fire" || st.kind === "mortar") v.setOnFire(4, true);
      } catch {}
    }
  }
  player.onScreenDisplay.setActionBar(`§6§lFired: §f${st.weapon}`);
}

// Interact with mob (Apex Saddle -> transform) or vehicle (Apex Wrench -> repair/revert)
world.beforeEvents.playerInteractWithEntity.subscribe((ev) => {
  const { player, target, itemStack } = ev;
  if (!itemStack) return;
  const targetVid = getVehicleId(target);

  if (itemStack.typeId === "apexdrive:apex_saddle" && !targetVid) {
    if (BLOCKED.has(target.typeId)) return;
    ev.cancel = true;
    const origType = target.typeId;
    const loc = { ...target.location };
    const dim = target.dimension;
    const vid = mapMobToVehicle(origType);
    system.run(() => {
      try {
        target.remove();
        const veh = dim.spawnEntity(`apexdrive:${vid}`, loc);
        veh.setDynamicProperty("ad:orig", origType);
        try { dim.spawnParticle("minecraft:large_explosion", { x: loc.x, y: loc.y + 0.8, z: loc.z }); } catch {}
        safePlay(player, "apexdrive.transform_in", 1.0, 1.0);
        player.onScreenDisplay.setActionBar(`§a§lTransformed into ${VEHICLE_STATS[vid].name}! §7(${VEHICLE_STATS[vid].weapon})`);
      } catch {}
    });
    return;
  }

  if (itemStack.typeId === "apexdrive:apex_wrench" && targetVid) {
    ev.cancel = true;
    const isSneak = player.isSneaking;
    system.run(() => {
      if (isSneak) {
        const orig = String(target.getDynamicProperty("ad:orig") || "minecraft:cow");
        const loc = { ...target.location };
        const dim = target.dimension;
        try {
          target.remove();
          dim.spawnEntity(orig, loc);
          safePlay(player, "apexdrive.transform_out", 0.95, 1.0);
          player.onScreenDisplay.setActionBar("§eReverted vehicle back to mob!");
        } catch {}
      } else {
        const hp = target.getComponent("minecraft:health");
        if (hp) hp.setCurrentValue(hp.effectiveMax);
        safePlay(player, "apexdrive.wrench_clank", 0.95, 1.05);
        const st = VEHICLE_STATS[targetVid];
        player.onScreenDisplay.setActionBar(`§b${st.name} §7| Repaired! | Weapon: §f${st.weapon}`);
      }
    });
  }
});

// While riding: use Apex Saddle -> Fire Weapon! Use Apex Wrench -> Nitro Boost!
world.afterEvents.itemUse.subscribe((ev) => {
  const { source: player, itemStack } = ev;
  if (!itemStack) return;
  const veh = getRidingVehicle(player);
  if (!veh) return;
  const vid = getVehicleId(veh);
  if (!vid) return;

  if (itemStack.typeId === "apexdrive:apex_saddle") {
    fireWeapon(player, veh, vid);
  } else if (itemStack.typeId === "apexdrive:apex_wrench") {
    const dir = player.getViewDirection();
    veh.applyImpulse({ x: dir.x * 1.15, y: (vid === "biplane" || vid === "hover") ? Math.max(0.15, dir.y * 0.7) : 0.08, z: dir.z * 1.15 });
    safePlay(player, "apexdrive.nitro_boost", 0.95, 1.05);
    try { player.dimension.spawnParticle("minecraft:basic_flame_particle", veh.location); } catch {}
    player.onScreenDisplay.setActionBar("§b§lNITRO BOOST!");
  }
});

// Flight lift & water skim tick for flying/aquatic vehicles
system.runInterval(() => {
  for (const player of world.getAllPlayers()) {
    const veh = getRidingVehicle(player);
    if (!veh) continue;
    const vid = getVehicleId(veh);
    if (vid === "biplane" || vid === "hover") {
      const dir = player.getViewDirection();
      if (dir.y > 0.25) {
        try { veh.applyImpulse({ x: dir.x * 0.08, y: 0.14, z: dir.z * 0.08 }); } catch {}
      }
    }
  }
}, 4);
'''


def main():
    icon_256 = make_pack_icon(256)
    avatar_512 = make_pack_icon(512)
    icon_256.save(OUT_DIR / "pack_icon.png")
    avatar_512.save(OUT_DIR / "avatar_512.png")
    make_preview(OUT_DIR / "apexdrive_bedrock_preview.png")

    geos = parse_all_geometries()

    bp_manifest = {
        "format_version": 2,
        "header": {
            "name": "ApexDrive BP v1.0.0",
            "description": "Transform any mob into 13 mob-shaped 3D armed vehicles with unique weapons, missiles & nitro! By Apex Abhi.",
            "uuid": BP_HEADER_UUID,
            "version": [1, 0, 0],
            "min_engine_version": [1, 21, 0],
        },
        "modules": [
            {"type": "data", "uuid": BP_DATA_UUID, "version": [1, 0, 0]},
            {
                "type": "script",
                "language": "javascript",
                "uuid": BP_SCRIPT_UUID,
                "version": [1, 0, 0],
                "entry": "scripts/main.js",
            },
        ],
        "dependencies": [
            {"uuid": RP_HEADER_UUID, "version": [1, 0, 0]},
            {"module_name": "@minecraft/server", "version": "1.14.0"},
        ],
        "metadata": {"authors": ["Apex Abhi"], "license": "MIT"},
    }

    rp_manifest = {
        "format_version": 2,
        "header": {
            "name": "ApexDrive RP v1.0.0",
            "description": "13 mob-shaped 3D vehicle models, textures & 10 original .ogg sounds for ApexDrive. By Apex Abhi.",
            "uuid": RP_HEADER_UUID,
            "version": [1, 0, 0],
            "min_engine_version": [1, 21, 0],
        },
        "modules": [{"type": "resources", "uuid": RP_RES_UUID, "version": [1, 0, 0]}],
        "metadata": {"authors": ["Apex Abhi"], "license": "MIT"},
    }

    sound_defs = {
        "format_version": "1.14.0",
        "sound_definitions": {
            f"apexdrive.{s}": {
                "category": "player",
                "sounds": [{"name": f"sounds/apexdrive/{s}", "volume": 1.0}],
            }
            for s in SOUNDS
        },
    }

    icon_bytes = png_bytes(icon_256)
    files = {
        "ApexDrive_BP/manifest.json": json.dumps(bp_manifest, indent=2).encode(),
        "ApexDrive_BP/pack_icon.png": icon_bytes,
        "ApexDrive_BP/scripts/main.js": MAIN_JS.encode(),
        "ApexDrive_RP/manifest.json": json.dumps(rp_manifest, indent=2).encode(),
        "ApexDrive_RP/pack_icon.png": icon_bytes,
        "ApexDrive_RP/sounds/sound_definitions.json": json.dumps(sound_defs, indent=2).encode(),
        "ApexDrive_RP/textures/items/apex_saddle.png": (ASSETS / "textures/item/apex_saddle.png").read_bytes(),
        "ApexDrive_RP/textures/items/apex_wrench.png": (ASSETS / "textures/item/apex_wrench.png").read_bytes(),
        "ApexDrive_RP/textures/item_texture.json": json.dumps({
            "resource_pack_name": "apexdrive",
            "texture_name": "atlas.items",
            "texture_data": {
                "apexdrive_apex_saddle": {"textures": "textures/items/apex_saddle"},
                "apexdrive_apex_wrench": {"textures": "textures/items/apex_wrench"},
            },
        }, indent=2).encode(),
        "ApexDrive_RP/texts/languages.json": json.dumps(["en_US"]).encode(),
    }

    # Custom items
    files["ApexDrive_BP/items/apex_saddle.json"] = json.dumps({
        "format_version": "1.21.0",
        "minecraft:item": {
            "description": {"identifier": "apexdrive:apex_saddle", "menu_category": {"category": "equipment"}},
            "components": {
                "minecraft:max_stack_size": 1,
                "minecraft:icon": "apexdrive_apex_saddle",
                "minecraft:display_name": {"value": "Apex Saddle"},
                "minecraft:use_modifiers": {"use_duration": 0.25},
            },
        },
    }, indent=2).encode()
    files["ApexDrive_BP/items/apex_wrench.json"] = json.dumps({
        "format_version": "1.21.0",
        "minecraft:item": {
            "description": {"identifier": "apexdrive:apex_wrench", "menu_category": {"category": "equipment"}},
            "components": {
                "minecraft:max_stack_size": 1,
                "minecraft:icon": "apexdrive_apex_wrench",
                "minecraft:display_name": {"value": "Apex Wrench"},
                "minecraft:hand_equipped": True,
                "minecraft:use_modifiers": {"use_duration": 0.25},
            },
        },
    }, indent=2).encode()

    # Recipes matching Java
    recipes = {
        "apex_saddle.json": {
            "format_version": "1.20.10",
            "minecraft:recipe_shaped": {
                "description": {"identifier": "apexdrive:apex_saddle"},
                "tags": ["crafting_table"],
                "pattern": ["CIC", "LRL", "IAI"],
                "key": {
                    "C": {"item": "minecraft:copper_ingot"},
                    "I": {"item": "minecraft:iron_ingot"},
                    "L": {"item": "minecraft:leather"},
                    "R": {"item": "minecraft:redstone"},
                    "A": {"item": "minecraft:amethyst_shard"},
                },
                "result": {"item": "apexdrive:apex_saddle", "count": 1},
            },
        },
        "apex_saddle_from_vanilla.json": {
            "format_version": "1.20.10",
            "minecraft:recipe_shapeless": {
                "description": {"identifier": "apexdrive:apex_saddle_from_vanilla"},
                "tags": ["crafting_table"],
                "ingredients": [
                    {"item": "minecraft:saddle"},
                    {"item": "minecraft:redstone"},
                    {"item": "minecraft:amethyst_shard"},
                    {"item": "minecraft:copper_ingot"},
                ],
                "result": {"item": "apexdrive:apex_saddle", "count": 1},
            },
        },
        "apex_wrench.json": {
            "format_version": "1.20.10",
            "minecraft:recipe_shaped": {
                "description": {"identifier": "apexdrive:apex_wrench"},
                "tags": ["crafting_table"],
                "pattern": [" C ", " I ", " R "],
                "key": {
                    "C": {"item": "minecraft:copper_ingot"},
                    "I": {"item": "minecraft:iron_ingot"},
                    "R": {"item": "minecraft:redstone"},
                },
                "result": {"item": "apexdrive:apex_wrench", "count": 1},
            },
        },
    }
    for rn, obj in recipes.items():
        files[f"ApexDrive_BP/recipes/{rn}"] = json.dumps(obj, indent=2).encode()

    # Sounds
    for s in SOUNDS:
        files[f"ApexDrive_RP/sounds/apexdrive/{s}.ogg"] = (ASSETS / f"sounds/{s}.ogg").read_bytes()

    lang_lines = [
        "item.apexdrive:apex_saddle=Apex Saddle",
        "item.apexdrive:apex_wrench=Apex Wrench",
    ]

    # All 13 vehicles (BP entity + RP client_entity + 3D geometry + 64x64 texture)
    for vid, vname, spd, hp, seat_y, fly, wat, lava, cd, wpn, egg_b, egg_o in VEHICLES:
        lang_lines.append(f"entity.apexdrive:{vid}.name={vname}")
        lang_lines.append(f"item.spawn_egg.entity.apexdrive:{vid}.name=Spawn {vname}")

        comps = {
            "minecraft:type_family": {"family": ["apexdrive_vehicle", vid]},
            "minecraft:collision_box": {"width": 1.6, "height": 1.2},
            "minecraft:health": {"value": hp, "max": hp},
            "minecraft:movement": {"value": spd},
            "minecraft:movement.basic": {},
            "minecraft:jump.static": {},
            "minecraft:input_ground_controlled": {},
            "minecraft:physics": {"has_gravity": True, "has_collision": True},
            "minecraft:pushable": {"is_pushable": False, "is_pushable_by_piston": True},
            "minecraft:rideable": {
                "seat_count": 1,
                "family_types": ["player"],
                "interact_text": "action.interact.ride.horse",
                "seats": {"position": [0.0, seat_y, 0.0]},
            },
            "minecraft:is_tamed": {},
            "minecraft:is_saddled": {},
        }
        if wat:
            comps["minecraft:buoyant"] = {
                "base_buoyancy": 1.0,
                "apply_gravity": True,
                "simulate_waves": True,
                "liquid_blocks": ["minecraft:water", "minecraft:flowing_water"] + (["minecraft:lava", "minecraft:flowing_lava"] if lava else []),
            }
        if lava:
            comps["minecraft:fire_immune"] = {}
        if fly:
            comps["minecraft:damage_sensor"] = {"triggers": {"cause": "fall", "deals_damage": False}}

        bp_ent = {
            "format_version": "1.21.0",
            "minecraft:entity": {
                "description": {
                    "identifier": f"apexdrive:{vid}",
                    "is_spawnable": True,
                    "is_summonable": True,
                    "is_experimental": False,
                },
                "components": comps,
            },
        }
        rp_ent = {
            "format_version": "1.10.0",
            "minecraft:client_entity": {
                "description": {
                    "identifier": f"apexdrive:{vid}",
                    "materials": {"default": "entity_alphatest"},
                    "textures": {"default": f"textures/entity/{vid}"},
                    "geometry": {"default": f"geometry.apexdrive.{vid}"},
                    "render_controllers": ["controller.render.default"],
                    "spawn_egg": {"base_color": egg_b, "overlay_color": egg_o},
                }
            },
        }
        files[f"ApexDrive_BP/entities/{vid}.json"] = json.dumps(bp_ent, indent=2).encode()
        files[f"ApexDrive_RP/entity/{vid}.entity.json"] = json.dumps(rp_ent, indent=2).encode()
        files[f"ApexDrive_RP/models/entity/{vid}.geo.json"] = json.dumps(geos[vid], indent=2).encode()
        files[f"ApexDrive_RP/textures/entity/{vid}.png"] = (ASSETS / f"textures/entity/{vid}.png").read_bytes()

    files["ApexDrive_RP/texts/en_US.lang"] = ("\n".join(lang_lines) + "\n").encode()

    with zipfile.ZipFile(PACK_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, data in sorted(files.items()):
            zf.writestr(rel, data)

    js_check = OUT_DIR / "_check_main.js"
    js_check.write_text(MAIN_JS)
    bone_counts = {k: len(v["minecraft:geometry"][0]["bones"]) for k, v in geos.items()}
    print(f"Built {PACK_PATH} ({PACK_PATH.stat().st_size} bytes, {len(files)} files)")
    print("3D vehicle bone counts:", bone_counts)


if __name__ == "__main__":
    main()
