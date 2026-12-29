#!/usr/bin/env python3
"""Build Echo Compass Bedrock v1.0.0 (.mcaddon = BP + RP).
Includes:
- Custom item: echocompass:echo_compass
- Custom block: echocompass:anchor_chime
- All 4 original .ogg sounds + sound_definitions.json
- Matching crafting recipes
- Full Script API (@minecraft/server 1.14.0): Death Echo, Spawner Sense, Home Anchor
  (persistent via dynamic properties, particle arc, pitch-scaled sonar ping, cross-dim info)
- Crisp procedural pixel-art pack_icon.png (256x256), avatar_512.png (512x512), preview PNG
"""
import json
import zipfile
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path("/home/antigravity/hollow-chime")
ASSETS = REPO / "echo-compass-264/src/main/resources/assets/echocompass"
OUT_DIR = REPO / "bedrock/echo-compass"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PACK_PATH = OUT_DIR / "EchoCompass-Bedrock-1.0.0.mcaddon"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

BP_HEADER_UUID = "1a8f3b20-5c41-4e77-a2d8-9f0c3b6e5021"
BP_DATA_UUID = "7e2c9d14-3b85-4a02-91f4-6d8a2c5b5022"
BP_SCRIPT_UUID = "c3d5e7a9-1f24-4b68-8c0e-4a7d9b2f5023"
RP_HEADER_UUID = "5b9e2a41-7d03-4c88-b6f2-1e8c4a9d5024"
RP_RES_UUID = "8f4a6c12-2e57-4d91-a3b5-7c0e2f8a5025"


def png_bytes(im):
    buf = BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def make_pack_icon(size=256):
    g = 32
    im = Image.new("RGBA", (g, g), (10, 18, 24, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, g - 1, g - 1], outline=(56, 212, 224, 255), width=2)
    # Sonar rings
    d.ellipse([3, 3, 28, 28], outline=(24, 88, 108, 255), width=1)
    d.ellipse([6, 6, 25, 25], outline=(188, 128, 72, 255), width=2)
    d.ellipse([8, 8, 23, 23], fill=(16, 28, 40, 255))
    # Echo amethyst rim accents
    for pt in [(15, 5), (16, 5), (15, 26), (16, 26), (5, 15), (5, 16), (26, 15), (26, 16)]:
        d.point(pt, fill=(195, 120, 255, 255))
    # Compass needle (cyan north / magenta south)
    d.polygon([(16, 9), (18, 16), (14, 16)], fill=(64, 240, 255, 255))
    d.polygon([(16, 23), (18, 16), (14, 16)], fill=(205, 110, 255, 255))
    d.rectangle([15, 15, 16, 16], fill=(255, 248, 220, 255))
    return im.resize((size, size), Image.NEAREST)


def make_preview(out_path):
    W, H = 960, 540
    im = Image.new("RGBA", (W, H), (10, 16, 22, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 92], fill=(14, 26, 36, 255))
    d.line([(0, 92), (W, 92)], fill=(56, 212, 224, 255), width=3)
    f_title = ImageFont.truetype(FONT_BOLD, 34)
    f_sub = ImageFont.truetype(FONT_BOLD, 16)
    f_lbl = ImageFont.truetype(FONT_MONO, 15)
    f_note = ImageFont.truetype(FONT_BOLD, 14)

    im.paste(make_pack_icon(68), (24, 12))
    d.text((108, 18), "ECHO COMPASS BEDROCK v1.0.0", font=f_title, fill=(235, 250, 255, 255))
    d.text((108, 58), "Sonar Finder Add-on (.mcaddon = BP + RP)  -  Death Echo, Spawner Sense & Home Anchor", font=f_sub, fill=(56, 212, 224, 255))

    # Show item & block icons
    cards = [
        ("ECHO COMPASS", ASSETS / "textures/item/echo_compass.png", "Use: Ping  |  Sneak+Use: Mode"),
        ("ANCHOR CHIME", ASSETS / "textures/block/anchor_chime.png", "Interact: Bind Home Anchor"),
    ]
    for i, (label, path, desc) in enumerate(cards):
        bx = 46 + i * 444
        by = 128
        d.rounded_rectangle([bx, by, bx + 424, by + 168], radius=12, fill=(16, 26, 38, 255), outline=(64, 180, 200, 255), width=2)
        tex = Image.open(path).convert("RGBA").resize((104, 104), Image.NEAREST)
        im.paste(tex, (bx + 26, by + 32), tex)
        d.text((bx + 152, by + 48), label, font=f_lbl, fill=(235, 250, 255, 255))
        d.text((bx + 152, by + 84), desc, font=f_note, fill=(110, 225, 240, 255))

    # 3 Mode boxes
    modes = [
        (46, (56, 220, 255, 255), "MODE 1: DEATH ECHO", "Tracks your last death", "location across worlds."),
        (344, (255, 92, 130, 255), "MODE 2: SPAWNER SENSE", "Scans nearby cave blocks", "for Mob Spawners (~20m)."),
        (642, (92, 245, 132, 255), "MODE 3: HOME ANCHOR", "Bind to Anchor Chime, Bed,", "or Campfire persistently."),
    ]
    for x, col, title, l1, l2 in modes:
        d.rounded_rectangle([x, 326, x + 272, 466], radius=10, fill=(14, 24, 34, 255), outline=col, width=2)
        d.text((x + 18, 348), title, font=f_lbl, fill=col)
        d.text((x + 18, 388), l1, font=f_note, fill=(220, 232, 245, 255))
        d.text((x + 18, 414), l2, font=f_note, fill=(220, 232, 245, 255))

    d.text((46, 496), "4 Original Sonar .ogg Sounds  -  Directional Particle Arc  -  Pitch-Scaled Ping  -  By Apex Abhi", font=f_note, fill=(145, 175, 195, 255))
    im.save(out_path)


MAIN_JS = r'''import { world, system } from "@minecraft/server";

const MODES = ["DEATH", "SPAWNER", "HOME"];
const MODE_LABELS = {
  DEATH: "§bDeath Echo",
  SPAWNER: "§dSpawner Sense",
  HOME: "§aHome Anchor"
};

function safePlay(player, soundId, vol = 0.9, pitch = 1.0) {
  try { player.playSound(soundId, { volume: vol, pitch }); } catch {}
}
function prettyDim(dimId) {
  if (dimId.includes("nether")) return "Nether";
  if (dimId.includes("the_end")) return "The End";
  return "Overworld";
}
function getMode(player) {
  return player.getDynamicProperty("ec:mode") || "DEATH";
}
function setMode(player, mode) {
  player.setDynamicProperty("ec:mode", mode);
}
function getStoredPos(player, prefix) {
  const s = player.getDynamicProperty(`ec:${prefix}`);
  if (!s) return null;
  try { return JSON.parse(String(s)); } catch { return null; }
}
function setStoredPos(player, prefix, loc, dimId) {
  player.setDynamicProperty(`ec:${prefix}`, JSON.stringify({
    x: Math.floor(loc.x),
    y: Math.floor(loc.y),
    z: Math.floor(loc.z),
    dim: dimId
  }));
}
function cardinal(dx, dz) {
  const angle = (Math.atan2(dz, dx) * 180 / Math.PI + 360) % 360;
  if (angle >= 337.5 || angle < 22.5) return "E";
  if (angle < 67.5) return "SE";
  if (angle < 112.5) return "S";
  if (angle < 157.5) return "SW";
  if (angle < 202.5) return "W";
  if (angle < 247.5) return "NW";
  if (angle < 292.5) return "N";
  return "NE";
}
function spawnArc(player, target, particleId) {
  const pLoc = player.location;
  const dx = target.x + 0.5 - pLoc.x;
  const dy = target.y + 0.5 - (pLoc.y + 1.2);
  const dz = target.z + 0.5 - pLoc.z;
  const len = Math.max(0.01, Math.hypot(dx, dy, dz));
  const ux = dx / len, uy = dy / len, uz = dz / len;
  for (let step = 1; step <= 6; step++) {
    const dist = 1.4 + step * 0.75;
    try {
      player.dimension.spawnParticle(particleId, {
        x: pLoc.x + ux * dist,
        y: pLoc.y + 1.3 + uy * dist,
        z: pLoc.z + uz * dist
      });
    } catch {}
  }
}

function pingTarget(player, target, label, color, particleId, missingMsg) {
  if (!target) {
    player.onScreenDisplay.setActionBar(`§7§o${missingMsg}`);
    safePlay(player, "echocompass.mode_switch", 0.7, 0.65);
    return;
  }
  const curDim = player.dimension.id;
  if (target.dim !== curDim) {
    player.onScreenDisplay.setActionBar(`${color}${label} • In ${prettyDim(target.dim)} (${target.x}, ${target.y}, ${target.z})`);
    safePlay(player, "echocompass.sonar_ping", 0.85, 0.72);
    return;
  }
  const dx = target.x - Math.floor(player.location.x);
  const dy = target.y - Math.floor(player.location.y);
  const dz = target.z - Math.floor(player.location.z);
  const dist = Math.round(Math.hypot(dx, dy, dz));
  const dir = cardinal(dx, dz);
  const elev = Math.abs(dy) >= 6 ? (dy > 0 ? ` • ${dy}↑` : ` • ${-dy}↓`) : "";
  const pitch = Math.max(0.7, Math.min(1.45, 1.45 - (dist / 220) * 0.75));
  safePlay(player, "echocompass.sonar_ping", 1.0, pitch);
  spawnArc(player, target, particleId);
  player.onScreenDisplay.setActionBar(`${color}§l${label} • ${dist}m ${dir}${elev}`);
}

function pingSpawner(player) {
  const dim = player.dimension;
  const px = Math.floor(player.location.x);
  const py = Math.floor(player.location.y);
  const pz = Math.floor(player.location.z);
  let best = null;
  let bestSq = 40 * 40;
  // Fast stepped scan within 24m horizontal, +/-16m vertical (budget-friendly for phones)
  const r = 20;
  for (let y = Math.max(-60, py - 14); y <= Math.min(120, py + 14); y += 2) {
    for (let x = px - r; x <= px + r; x += 2) {
      for (let z = pz - r; z <= pz + r; z += 2) {
        try {
          const b = dim.getBlock({ x, y, z });
          if (b && b.typeId === "minecraft:mob_spawner") {
            const dSq = (x - px) ** 2 + (y - py) ** 2 + (z - pz) ** 2;
            if (dSq < bestSq) { bestSq = dSq; best = { x, y, z, dim: dim.id }; }
          }
          // Check adjacent cell offset quickly for odd coordinates
          const b2 = dim.getBlock({ x: x + 1, y: y + 1, z: z + 1 });
          if (b2 && b2.typeId === "minecraft:mob_spawner") {
            const dSq2 = (x + 1 - px) ** 2 + (y + 1 - py) ** 2 + (z + 1 - pz) ** 2;
            if (dSq2 < bestSq) { bestSq = dSq2; best = { x: x + 1, y: y + 1, z: z + 1, dim: dim.id }; }
          }
        } catch {}
      }
    }
  }
  if (!best) {
    player.onScreenDisplay.setActionBar("§7§oNo Mob Spawner detected nearby (~20m scan).");
    safePlay(player, "echocompass.mode_switch", 0.7, 0.7);
    return;
  }
  const dx = best.x - px, dy = best.y - py, dz = best.z - pz;
  const dist = Math.round(Math.hypot(dx, dy, dz));
  const elev = Math.abs(dy) >= 4 ? (dy > 0 ? ` • ${dy}↑` : ` • ${-dy}↓`) : "";
  safePlay(player, "echocompass.spawner_sense", 1.0, 1.05);
  spawnArc(player, best, "minecraft:witchspell");
  player.onScreenDisplay.setActionBar(`§d§lSpawner • ${dist}m ${cardinal(dx, dz)}${elev}`);
}

// Record death location automatically
world.afterEvents.entityDie.subscribe((ev) => {
  const ent = ev.deadEntity;
  if (ent.typeId !== "minecraft:player") return;
  try {
    setStoredPos(ent, "death", ent.location, ent.dimension.id);
  } catch {}
});

// Right-click Echo Compass: ping or sneak+use to switch mode
world.afterEvents.itemUse.subscribe((ev) => {
  const { source: player, itemStack } = ev;
  if (!itemStack || itemStack.typeId !== "echocompass:echo_compass") return;
  if (player.isSneaking) {
    const cur = getMode(player);
    const next = MODES[(MODES.indexOf(cur) + 1) % MODES.length];
    setMode(player, next);
    safePlay(player, "echocompass.mode_switch", 0.85, 1.15);
    player.onScreenDisplay.setActionBar(`§fMode: ${MODE_LABELS[next]}`);
    return;
  }
  const mode = getMode(player);
  if (mode === "DEATH") {
    pingTarget(player, getStoredPos(player, "death"), "Death Echo", "§b", "minecraft:blue_flame_particle", "No death echo recorded yet.");
  } else if (mode === "HOME") {
    pingTarget(player, getStoredPos(player, "home"), "Home Anchor", "§a", "minecraft:villager_happy", "No Home Anchor set (interact with Anchor Chime or Sneak+Bed).");
  } else {
    pingSpawner(player);
  }
});

// Bind Home Anchor on Anchor Chime (or Sneak+Bed / Campfire)
world.beforeEvents.playerInteractWithBlock.subscribe((ev) => {
  const id = ev.block.typeId;
  const isAnchor = id === "echocompass:anchor_chime";
  const isOptional = ev.player.isSneaking && (id.includes("bed") || id.includes("campfire"));
  if (!isAnchor && !isOptional) return;
  const player = ev.player;
  const loc = { x: ev.block.location.x, y: ev.block.location.y, z: ev.block.location.z };
  const dimId = player.dimension.id;
  system.run(() => {
    setStoredPos(player, "home", loc, dimId);
    safePlay(player, "echocompass.anchor_bind", 0.95, 1.0);
    player.onScreenDisplay.setActionBar(`§a§lHome Anchor bound! §7(${loc.x}, ${loc.y}, ${loc.z})`);
  });
});
'''


def main():
    icon_256 = make_pack_icon(256)
    avatar_512 = make_pack_icon(512)
    icon_256.save(OUT_DIR / "pack_icon.png")
    avatar_512.save(OUT_DIR / "avatar_512.png")
    make_preview(OUT_DIR / "echo_compass_bedrock_preview.png")

    bp_manifest = {
        "format_version": 2,
        "header": {
            "name": "Echo Compass BP v1.0.0",
            "description": "Sonar Echo Compass & Anchor Chime add-on: Death Echo, Spawner Sense & persistent Home Anchor. By Apex Abhi.",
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
            "name": "Echo Compass RP v1.0.0",
            "description": "Textures & 4 original sonar .ogg sounds for Echo Compass. By Apex Abhi.",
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
            f"echocompass.{s}": {
                "category": "player",
                "sounds": [{"name": f"sounds/echocompass/{s}", "volume": 1.0}],
            }
            for s in ["sonar_ping", "spawner_sense", "mode_switch", "anchor_bind"]
        },
    }

    compass_item = {
        "format_version": "1.21.0",
        "minecraft:item": {
            "description": {"identifier": "echocompass:echo_compass", "menu_category": {"category": "equipment"}},
            "components": {
                "minecraft:max_stack_size": 1,
                "minecraft:icon": "echocompass_echo_compass",
                "minecraft:display_name": {"value": "Echo Compass"},
                "minecraft:use_modifiers": {"use_duration": 0.25},
            },
        },
    }

    anchor_block = {
        "format_version": "1.21.0",
        "minecraft:block": {
            "description": {"identifier": "echocompass:anchor_chime", "menu_category": {"category": "items"}},
            "components": {
                "minecraft:destructible_by_mining": {"seconds_to_destroy": 2.0},
                "minecraft:destructible_by_explosion": {"explosion_resistance": 6},
                "minecraft:material_instances": {
                    "*": {"texture": "echocompass_anchor_chime", "render_method": "opaque"},
                    "up": {"texture": "echocompass_anchor_chime_top", "render_method": "opaque"},
                },
                "minecraft:light_emission": 6,
                "minecraft:map_color": "#38D4E0",
            },
        },
    }

    recipes = {
        "echo_compass.json": {
            "format_version": "1.20.10",
            "minecraft:recipe_shaped": {
                "description": {"identifier": "echocompass:echo_compass"},
                "tags": ["crafting_table"],
                "pattern": ["CAC", "ARA", "CSC"],
                "key": {
                    "C": {"item": "minecraft:copper_ingot"},
                    "A": {"item": "minecraft:amethyst_shard"},
                    "R": {"item": "minecraft:redstone"},
                    "S": {"item": "minecraft:string"},
                },
                "result": {"item": "echocompass:echo_compass", "count": 1},
            },
        },
        "anchor_chime.json": {
            "format_version": "1.20.10",
            "minecraft:recipe_shaped": {
                "description": {"identifier": "echocompass:anchor_chime"},
                "tags": ["crafting_table"],
                "pattern": ["CAC", "AIA", "CCC"],
                "key": {
                    "C": {"item": "minecraft:copper_ingot"},
                    "A": {"item": "minecraft:amethyst_shard"},
                    "I": {"item": "minecraft:iron_ingot"},
                },
                "result": {"item": "echocompass:anchor_chime", "count": 1},
            },
        },
    }

    item_texture = {
        "resource_pack_name": "echocompass",
        "texture_name": "atlas.items",
        "texture_data": {"echocompass_echo_compass": {"textures": "textures/items/echo_compass"}},
    }
    terrain_texture = {
        "resource_pack_name": "echocompass",
        "texture_name": "atlas.terrain",
        "padding": 8,
        "num_mip_levels": 4,
        "texture_data": {
            "echocompass_anchor_chime": {"textures": "textures/blocks/anchor_chime"},
            "echocompass_anchor_chime_top": {"textures": "textures/blocks/anchor_chime_top"},
        },
    }
    lang = "\n".join([
        "item.echocompass:echo_compass=Echo Compass",
        "tile.echocompass:anchor_chime.name=Anchor Chime",
    ]) + "\n"

    icon_bytes = png_bytes(icon_256)
    files = {
        "EchoCompass_BP/manifest.json": json.dumps(bp_manifest, indent=2).encode(),
        "EchoCompass_BP/pack_icon.png": icon_bytes,
        "EchoCompass_BP/scripts/main.js": MAIN_JS.encode(),
        "EchoCompass_BP/items/echo_compass.json": json.dumps(compass_item, indent=2).encode(),
        "EchoCompass_BP/blocks/anchor_chime.json": json.dumps(anchor_block, indent=2).encode(),
        "EchoCompass_RP/manifest.json": json.dumps(rp_manifest, indent=2).encode(),
        "EchoCompass_RP/pack_icon.png": icon_bytes,
        "EchoCompass_RP/sounds/sound_definitions.json": json.dumps(sound_defs, indent=2).encode(),
        "EchoCompass_RP/textures/item_texture.json": json.dumps(item_texture, indent=2).encode(),
        "EchoCompass_RP/textures/terrain_texture.json": json.dumps(terrain_texture, indent=2).encode(),
        "EchoCompass_RP/texts/en_US.lang": lang.encode(),
        "EchoCompass_RP/texts/languages.json": json.dumps(["en_US"]).encode(),
        "EchoCompass_RP/textures/items/echo_compass.png": (ASSETS / "textures/item/echo_compass.png").read_bytes(),
        "EchoCompass_RP/textures/blocks/anchor_chime.png": (ASSETS / "textures/block/anchor_chime.png").read_bytes(),
        "EchoCompass_RP/textures/blocks/anchor_chime_top.png": (ASSETS / "textures/block/anchor_chime_top.png").read_bytes(),
    }
    for name, obj in recipes.items():
        files[f"EchoCompass_BP/recipes/{name}"] = json.dumps(obj, indent=2).encode()
    for s in ["sonar_ping", "spawner_sense", "mode_switch", "anchor_bind"]:
        files[f"EchoCompass_RP/sounds/echocompass/{s}.ogg"] = (ASSETS / f"sounds/{s}.ogg").read_bytes()

    with zipfile.ZipFile(PACK_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, data in sorted(files.items()):
            zf.writestr(rel, data)

    js_check = OUT_DIR / "_check_main.js"
    js_check.write_text(MAIN_JS)
    print(f"Built {PACK_PATH} ({PACK_PATH.stat().st_size} bytes, {len(files)} files)")


if __name__ == "__main__":
    main()
