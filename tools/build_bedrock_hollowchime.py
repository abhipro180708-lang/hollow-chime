#!/usr/bin/env python3
"""Build Hollow Chime Bedrock v1.0.0 (.mcaddon = BP + RP).
Includes:
- Exact 3D Bedrock geometry for Bell Wraith (converted from ChimeWraithModel.java)
- All 6 original .ogg horror sounds + sound_definitions.json
- Custom entity: hollowchime:chime_wraith
- Custom items: hollowchime:tuning_chime, hollowchime:hush_charm
- Custom block: hollowchime:cracked_bell
- Matching crafting recipes + loot table
- Full Script API (@minecraft/server 1.14.0) Resonance horror system
- Crisp procedural pixel-art pack_icon.png (256x256), avatar_512.png (512x512), preview PNG
"""
import json
import zipfile
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO = Path("/home/antigravity/hollow-chime")
ASSETS = REPO / "hollow-chime-264/src/main/resources/assets/hollowchime"
OUT_DIR = REPO / "bedrock/hollow-chime"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PACK_PATH = OUT_DIR / "HollowChime-Bedrock-1.0.0.mcaddon"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# Unique UUIDv4s for BP & RP
BP_HEADER_UUID = "9f3d4c18-62a5-4b70-9c83-2d5e7a1f4011"
BP_DATA_UUID = "3a8e1b62-4d90-4f12-8b76-5c0d9e2a4012"
BP_SCRIPT_UUID = "7d2c9a45-1e83-4c64-a5f1-8b3e6d0c4013"
RP_HEADER_UUID = "4e1b7f90-8c32-4a56-b7d4-1f9a3c5e4014"
RP_RES_UUID = "c6a42d81-5f07-4e93-91b8-4d2f7a8c4015"


def png_bytes(im):
    buf = BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def make_pack_icon(size=256):
    g = 32
    im = Image.new("RGBA", (g, g), (12, 10, 18, 255))
    d = ImageDraw.Draw(im)
    # Vignette frame
    d.rectangle([0, 0, g - 1, g - 1], outline=(168, 128, 86, 255), width=2)
    d.rectangle([2, 2, g - 3, g - 3], outline=(72, 46, 58, 255), width=1)
    # Hanging chain
    d.rectangle([15, 3, 16, 7], fill=(130, 125, 140, 255))
    # Cracked bronze bell silhouette
    d.polygon([(11, 8), (20, 8), (23, 19), (25, 22), (6, 22), (8, 19)], fill=(142, 98, 56, 255))
    d.polygon([(12, 9), (16, 9), (14, 21), (8, 21)], fill=(178, 130, 74, 255))
    # Rim
    d.rectangle([5, 21, 26, 23], fill=(116, 78, 42, 255))
    # Glowing spectral crack
    crack = [(17, 9), (16, 12), (18, 14), (16, 17), (17, 20), (16, 22)]
    for i in range(len(crack) - 1):
        d.line([crack[i], crack[i + 1]], fill=(120, 235, 255, 255), width=1)
    # Clapper + sound rings
    d.rectangle([14, 24, 17, 26], fill=(190, 245, 255, 255))
    d.arc([3, 14, 28, 30], start=20, end=70, fill=(90, 195, 225, 180))
    d.arc([3, 14, 28, 30], start=110, end=160, fill=(90, 195, 225, 180))
    # Eerie eyes inside bell glow
    d.point((13, 15), fill=(255, 255, 255, 255))
    d.point((19, 15), fill=(120, 245, 255, 255))
    return im.resize((size, size), Image.NEAREST)


def make_preview(out_path):
    W, H = 960, 540
    im = Image.new("RGBA", (W, H), (11, 9, 17, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 92], fill=(22, 16, 30, 255))
    d.line([(0, 92), (W, 92)], fill=(176, 126, 72, 255), width=3)
    f_title = ImageFont.truetype(FONT_BOLD, 34)
    f_sub = ImageFont.truetype(FONT_BOLD, 16)
    f_lbl = ImageFont.truetype(FONT_MONO, 15)
    f_note = ImageFont.truetype(FONT_BOLD, 14)

    im.paste(make_pack_icon(68), (24, 12))
    d.text((108, 18), "HOLLOW CHIME BEDROCK v1.0.0", font=f_title, fill=(248, 238, 224, 255))
    d.text((108, 58), "Acoustic Horror Add-on (.mcaddon = BP + RP)  -  Bell Wraith, Custom Sounds & Resonance", font=f_sub, fill=(130, 228, 245, 255))

    # Show original item & block textures
    show = [
        ("TUNING CHIME", ASSETS / "textures/item/tuning_chime.png", "Banish Wraith"),
        ("HUSH CHARM", ASSETS / "textures/item/hush_charm.png", "Slows Horror"),
        ("CRACKED BELL", ASSETS / "textures/block/cracked_bell.png", "Toll Early"),
    ]
    for i, (label, path, desc) in enumerate(show):
        bx = 46 + i * 195
        by = 132
        d.rounded_rectangle([bx, by, bx + 170, by + 190], radius=10, fill=(20, 16, 28, 255), outline=(120, 86, 56, 255), width=2)
        tex = Image.open(path).convert("RGBA").resize((96, 96), Image.NEAREST)
        im.paste(tex, (bx + 37, by + 18), tex)
        d.text((bx + 18, by + 126), label, font=f_lbl, fill=(245, 225, 195, 255))
        d.text((bx + 18, by + 150), desc, font=f_note, fill=(120, 228, 245, 255))

    # Bell Wraith card on right (assemble real front faces from chime_wraith.png UV)
    d.rounded_rectangle([640, 132, 914, 322], radius=10, fill=(20, 14, 28, 255), outline=(110, 215, 240, 255), width=2)
    w_sheet = Image.open(ASSETS / "textures/entity/chime_wraith.png").convert("RGBA")
    sprite = Image.new("RGBA", (22, 34), (0, 0, 0, 0))
    # Belfry cage front (10,10)-(20,20), upper cloak (6,26)-(16,38), lower cloak (8,48)-(20,60), arms (38,22)-(40,37)
    sprite.paste(w_sheet.crop((10, 10, 20, 20)), (6, 0), w_sheet.crop((10, 10, 20, 20)))
    sprite.paste(w_sheet.crop((6, 26, 16, 38)), (6, 10), w_sheet.crop((6, 26, 16, 38)))
    sprite.paste(w_sheet.crop((8, 48, 20, 60)), (5, 21), w_sheet.crop((8, 48, 20, 60)))
    sprite.paste(w_sheet.crop((38, 22, 40, 37)), (4, 11), w_sheet.crop((38, 22, 40, 37)))
    sprite.paste(w_sheet.crop((38, 22, 40, 37)), (16, 11), w_sheet.crop((38, 22, 40, 37)))
    sprite_big = sprite.resize((88, 136), Image.NEAREST)
    im.paste(sprite_big, (733, 142), sprite_big)
    d.text((692, 278), "BELL WRAITH (3D)", font=f_lbl, fill=(120, 235, 255, 255))
    d.text((692, 298), "6 Original .ogg Sounds", font=ImageFont.truetype(FONT_BOLD, 12), fill=(220, 210, 230, 255))

    # Feature list box
    d.rounded_rectangle([46, 350, 914, 488], radius=12, fill=(18, 14, 26, 255), outline=(92, 68, 108, 255), width=2)
    feats = [
        "RESONANCE (0-100): Sprinting & mining underground builds acoustic dread (Stages 0-3).",
        "HORROR AUDIO: Distant hollow tolls, heartbeat, whispers & stalking Bell Wraith spawns.",
        "SURVIVAL TOOLS: Crouch or carry Hush Charm to quiet down; Tuning Chime banishes Wraiths.",
        "CRAFTABLE RECIPES: Tuning Chime, Hush Charm & Cracked Bell (Script API v1.14.0).",
    ]
    f_feat = ImageFont.truetype(FONT_BOLD, 13)
    for i, line in enumerate(feats):
        d.text((66, 372 + i * 28), "- " + line, font=f_feat, fill=(230, 224, 240, 255))

    d.text((46, 505), "100% Original Textures, 3D Geometry & Audio  -  By Apex Abhi  -  Enable Holiday/Script API if prompted.", font=f_note, fill=(155, 140, 175, 255))
    im.save(out_path)


def make_wraith_geo():
    # Converted directly from ChimeWraithModel.java (Bedrock Y = 24 - (jy + sy))
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.hollowchime.chime_wraith",
                    "texture_width": 64,
                    "texture_height": 64,
                    "visible_bounds_width": 2,
                    "visible_bounds_height": 3,
                    "visible_bounds_offset": [0, 1.5, 0],
                },
                "bones": [
                    {"name": "root", "pivot": [0, 0, 0]},
                    {
                        "name": "cloak_upper",
                        "parent": "root",
                        "pivot": [0, 26, 0],
                        "cubes": [{"origin": [-5, 14, -3], "size": [10, 12, 6], "uv": [0, 20]}],
                    },
                    {
                        "name": "belfry_cage",
                        "parent": "cloak_upper",
                        "pivot": [0, 26, 0],
                        "cubes": [{"origin": [-5, 26, -5], "size": [10, 10, 10], "uv": [0, 0]}],
                    },
                    {
                        "name": "clapper",
                        "parent": "belfry_cage",
                        "pivot": [0, 26, 0],
                        "cubes": [{"origin": [-2, 27, -2], "size": [4, 6, 4], "uv": [42, 0]}],
                    },
                    {
                        "name": "cloak_lower",
                        "parent": "cloak_upper",
                        "pivot": [0, 15, 0],
                        "cubes": [{"origin": [-6, 3, -4], "size": [12, 12, 8], "uv": [0, 40]}],
                    },
                    {
                        "name": "left_arm",
                        "parent": "cloak_upper",
                        "pivot": [6, 25, 0],
                        "cubes": [{"origin": [5, 10, -1], "size": [2, 15, 2], "uv": [36, 20]}],
                    },
                    {
                        "name": "right_arm",
                        "parent": "cloak_upper",
                        "pivot": [-6, 25, 0],
                        "cubes": [{"origin": [-7, 10, -1], "size": [2, 15, 2], "uv": [36, 20], "mirror": True}],
                    },
                    {
                        "name": "ribbon",
                        "parent": "cloak_upper",
                        "pivot": [0, 25, 3.2],
                        "cubes": [{"origin": [-2, 11, 3.2], "size": [4, 14, 1], "uv": [48, 20]}],
                    },
                ],
            }
        ],
    }


MAIN_JS = r'''import { world, system } from "@minecraft/server";

const STAGE1_WHISPERS = [
  "That footstep wasn't yours.",
  "The stone remembered that strike.",
  "Stop. Listen behind you.",
  "Did the tunnel just answer?"
];
const STAGE2_WHISPERS = [
  "It learns the rhythm of your steps.",
  "Something hung a bell in the dark.",
  "Don't look too fast - it blinks away.",
  "Hold still and let the silence pass."
];
const STAGE3_WHISPERS = [
  "THE BELL HAS FOUND YOU.",
  "CROUCH. STOP MAKING SOUND.",
  "RING THE CHIME TO BREAK IT."
];

const state = new Map();
function getData(player) {
  let d = state.get(player.id);
  if (!d) {
    d = { resonance: 0, lastStage: 0, nextAmbient: 0, nextHeart: 0, nextWraith: 0 };
    state.set(player.id, d);
  }
  return d;
}
function getStage(r) {
  if (r < 25) return 0;
  if (r < 50) return 1;
  if (r < 75) return 2;
  return 3;
}
function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}
function hasHushCharm(player) {
  const inv = player.getComponent("minecraft:inventory")?.container;
  if (!inv) return false;
  for (let i = 0; i < inv.size; i++) {
    const it = inv.getItem(i);
    if (it && it.typeId === "hollowchime:hush_charm") return true;
  }
  return false;
}
function pick(arr) {
  return arr[Math.floor(Math.random() * arr.length)];
}
function safePlay(player, soundId, vol = 0.8, pitch = 1.0) {
  try {
    player.playSound(soundId, { volume: vol, pitch });
  } catch {}
}

function addResonance(player, delta) {
  const d = getData(player);
  const mult = delta > 0 && hasHushCharm(player) ? 0.35 : 1.0;
  d.resonance = clamp(d.resonance + delta * mult, 0, 100);
  const st = getStage(d.resonance);
  if (st > d.lastStage) {
    if (st === 1) {
      safePlay(player, "hollowchime.echo_whisper", 0.65, 0.95);
      player.onScreenDisplay.setActionBar("§7§o" + pick(STAGE1_WHISPERS));
    } else if (st === 2) {
      safePlay(player, "hollowchime.hollow_toll", 0.85, 0.85);
      player.onScreenDisplay.setActionBar("§3§o" + pick(STAGE2_WHISPERS));
    } else if (st === 3) {
      safePlay(player, "hollowchime.cracked_bell_ring", 1.0, 0.78);
      player.onScreenDisplay.setActionBar("§c§l" + pick(STAGE3_WHISPERS));
    }
  }
  d.lastStage = st;
}

function spawnWraithBehind(player) {
  try {
    const dir = player.getViewDirection();
    const dist = 7 + Math.random() * 5;
    const loc = {
      x: Math.floor(player.location.x - dir.x * dist) + 0.5,
      y: Math.floor(player.location.y),
      z: Math.floor(player.location.z - dir.z * dist) + 0.5
    };
    const w = player.dimension.spawnEntity("hollowchime:chime_wraith", loc);
    w.triggerEvent("hollowchime:stalker");
    safePlay(player, "hollowchime.hollow_toll", 0.75, 0.72);
  } catch {}
}

// Mining raises resonance underground
world.afterEvents.playerBreakBlock.subscribe((ev) => {
  const p = ev.player;
  const underground = p.location.y < 52 ? 1.8 : 0.7;
  addResonance(p, underground);
});

// Tuning Chime: read resonance + banish nearby Bell Wraiths
world.afterEvents.itemUse.subscribe((ev) => {
  const { source: player, itemStack } = ev;
  if (!itemStack || itemStack.typeId !== "hollowchime:tuning_chime") return;
  const d = getData(player);
  const st = getStage(d.resonance);
  safePlay(player, "hollowchime.chime_pulse", 0.9, 1.0 + st * 0.08);
  const nearby = player.dimension.getEntities({
    type: "hollowchime:chime_wraith",
    location: player.location,
    maxDistance: 18
  });
  let banished = 0;
  for (const w of nearby) {
    try {
      player.dimension.spawnParticle("minecraft:sonic_explosion", w.location);
      w.remove();
      banished++;
    } catch {}
  }
  if (banished > 0) {
    d.resonance = clamp(d.resonance - 28, 0, 100);
    d.lastStage = getStage(d.resonance);
    safePlay(player, "hollowchime.wraith_vanish", 0.95, 1.0);
    player.onScreenDisplay.setActionBar(`§b§lBanished ${banished} Bell Wraith${banished > 1 ? "s" : ""}! §7(Resonance ${Math.round(d.resonance)})`);
  } else {
    const color = st >= 3 ? "§c" : st === 2 ? "§3" : st === 1 ? "§e" : "§a";
    player.onScreenDisplay.setActionBar(`${color}Resonance: ${Math.round(d.resonance)}/100 §7(Stage ${st})`);
  }
});

// Cracked Bronze Bell block interaction: toll cursed bell early
world.beforeEvents.playerInteractWithBlock.subscribe((ev) => {
  if (ev.block.typeId !== "hollowchime:cracked_bell") return;
  const player = ev.player;
  system.run(() => {
    const d = getData(player);
    d.resonance = clamp(d.resonance + 35, 0, 100);
    d.lastStage = getStage(d.resonance);
    safePlay(player, "hollowchime.cracked_bell_ring", 1.0, 0.72);
    player.onScreenDisplay.setActionBar(`§c§oThe cracked bell tolls... §7(Resonance ${Math.round(d.resonance)})`);
    spawnWraithBehind(player);
  });
});

// Main resonance loop (every 20 ticks = 1s)
system.runInterval(() => {
  const tick = system.currentTick;
  for (const player of world.getAllPlayers()) {
    const d = getData(player);
    const vel = player.getVelocity();
    const speed = Math.hypot(vel.x, vel.z);
    if (player.isSneaking) {
      addResonance(player, -2.2);
    } else if (player.isSprinting && speed > 0.1) {
      addResonance(player, player.location.y < 52 ? 1.6 : 0.6);
    } else if (speed < 0.05) {
      addResonance(player, -0.6);
    }
    const st = getStage(d.resonance);
    if (st >= 1 && tick >= d.nextAmbient) {
      d.nextAmbient = tick + Math.max(180, 520 - st * 110);
      safePlay(player, st === 1 ? "hollowchime.echo_whisper" : "hollowchime.hollow_toll", 0.55 + st * 0.1, 0.8 + Math.random() * 0.25);
      const line = st === 1 ? pick(STAGE1_WHISPERS) : st === 2 ? pick(STAGE2_WHISPERS) : pick(STAGE3_WHISPERS);
      player.onScreenDisplay.setActionBar((st >= 3 ? "§c§l" : "§7§o") + line);
    }
    if (st >= 2 && tick >= d.nextHeart) {
      d.nextHeart = tick + (st >= 3 ? 40 : 85);
      safePlay(player, "hollowchime.heartbeat_low", st >= 3 ? 0.9 : 0.55, 0.9 + Math.random() * 0.15);
    }
    if (st >= 2 && tick >= d.nextWraith) {
      d.nextWraith = tick + (st >= 3 ? 340 : 700);
      spawnWraithBehind(player);
    }
  }
}, 20);
'''


def main():
    icon_256 = make_pack_icon(256)
    avatar_512 = make_pack_icon(512)
    icon_256.save(OUT_DIR / "pack_icon.png")
    avatar_512.save(OUT_DIR / "avatar_512.png")
    make_preview(OUT_DIR / "hollow_chime_bedrock_preview.png")

    bp_manifest = {
        "format_version": 2,
        "header": {
            "name": "Hollow Chime BP v1.0.0",
            "description": "Acoustic horror add-on featuring Resonance dread, Bell Wraith stalker, Tuning Chime, Hush Charm & Cracked Bell. By Apex Abhi.",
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
            "name": "Hollow Chime RP v1.0.0",
            "description": "Textures, 3D Bell Wraith geometry & 6 original horror .ogg sounds for Hollow Chime. By Apex Abhi.",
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
            f"hollowchime.{s}": {
                "category": "hostile" if s in ("hollow_toll", "cracked_bell_ring", "wraith_vanish") else "ambient",
                "sounds": [{"name": f"sounds/hollowchime/{s}", "volume": 1.0, "stream": s == "hollow_toll"}],
            }
            for s in ["hollow_toll", "cracked_bell_ring", "echo_whisper", "chime_pulse", "wraith_vanish", "heartbeat_low"]
        },
    }

    wraith_bp = {
        "format_version": "1.21.0",
        "minecraft:entity": {
            "description": {
                "identifier": "hollowchime:chime_wraith",
                "is_spawnable": True,
                "is_summonable": True,
                "is_experimental": False,
            },
            "component_groups": {
                "hollowchime:stalker": {
                    "minecraft:movement": {"value": 0.30},
                    "minecraft:attack": {"damage": 5},
                }
            },
            "components": {
                "minecraft:type_family": {"family": ["chime_wraith", "monster", "undead"]},
                "minecraft:collision_box": {"width": 0.7, "height": 2.2},
                "minecraft:health": {"value": 34, "max": 34},
                "minecraft:movement": {"value": 0.24},
                "minecraft:movement.basic": {},
                "minecraft:jump.static": {},
                "minecraft:navigation.walk": {"can_path_over_water": True},
                "minecraft:physics": {"has_gravity": True, "has_collision": True},
                "minecraft:attack": {"damage": 4},
                "minecraft:follow_range": {"value": 32, "max": 32},
                "minecraft:loot": {"table": "loot_tables/entities/chime_wraith.json"},
                "minecraft:behavior.melee_attack": {"priority": 2, "speed_multiplier": 1.25, "track_target": True},
                "minecraft:behavior.nearest_attackable_target": {
                    "priority": 1,
                    "entity_types": [{"filters": {"test": "is_family", "subject": "other", "value": "player"}, "max_dist": 24}],
                },
                "minecraft:behavior.look_at_player": {"priority": 4, "look_distance": 16},
                "minecraft:behavior.random_stroll": {"priority": 5, "speed_multiplier": 0.7},
            },
            "events": {
                "hollowchime:stalker": {"add": {"component_groups": ["hollowchime:stalker"]}}
            },
        },
    }

    wraith_rp = {
        "format_version": "1.10.0",
        "minecraft:client_entity": {
            "description": {
                "identifier": "hollowchime:chime_wraith",
                "materials": {"default": "entity_alphatest"},
                "textures": {"default": "textures/entity/chime_wraith"},
                "geometry": {"default": "geometry.hollowchime.chime_wraith"},
                "render_controllers": ["controller.render.default"],
                "spawn_egg": {"base_color": "#2A1F33", "overlay_color": "#6AE4F5"},
            }
        },
    }

    tuning_chime_item = {
        "format_version": "1.21.0",
        "minecraft:item": {
            "description": {"identifier": "hollowchime:tuning_chime", "menu_category": {"category": "equipment"}},
            "components": {
                "minecraft:max_stack_size": 1,
                "minecraft:icon": "hollowchime_tuning_chime",
                "minecraft:display_name": {"value": "Copper Tuning Chime"},
                "minecraft:hand_equipped": True,
                "minecraft:use_modifiers": {"use_duration": 0.3},
            },
        },
    }

    hush_charm_item = {
        "format_version": "1.21.0",
        "minecraft:item": {
            "description": {"identifier": "hollowchime:hush_charm", "menu_category": {"category": "items"}},
            "components": {
                "minecraft:max_stack_size": 1,
                "minecraft:icon": "hollowchime_hush_charm",
                "minecraft:display_name": {"value": "Hush Charm"},
            },
        },
    }

    cracked_bell_block = {
        "format_version": "1.21.0",
        "minecraft:block": {
            "description": {"identifier": "hollowchime:cracked_bell", "menu_category": {"category": "items"}},
            "components": {
                "minecraft:destructible_by_mining": {"seconds_to_destroy": 2.5},
                "minecraft:destructible_by_explosion": {"explosion_resistance": 6},
                "minecraft:material_instances": {
                    "*": {"texture": "hollowchime_cracked_bell", "render_method": "opaque"},
                    "up": {"texture": "hollowchime_cracked_bell_top", "render_method": "opaque"},
                },
                "minecraft:light_emission": 3,
                "minecraft:map_color": "#8E6238",
            },
        },
    }

    recipes = {
        "tuning_chime.json": {
            "format_version": "1.20.10",
            "minecraft:recipe_shaped": {
                "description": {"identifier": "hollowchime:tuning_chime"},
                "tags": ["crafting_table"],
                "pattern": ["C C", "CAC", " S "],
                "key": {
                    "C": {"item": "minecraft:copper_ingot"},
                    "A": {"item": "minecraft:amethyst_shard"},
                    "S": {"item": "minecraft:string"},
                },
                "result": {"item": "hollowchime:tuning_chime", "count": 1},
            },
        },
        "hush_charm.json": {
            "format_version": "1.20.10",
            "minecraft:recipe_shaped": {
                "description": {"identifier": "hollowchime:hush_charm"},
                "tags": ["crafting_table"],
                "pattern": [" S ", "WAW", " F "],
                "key": {
                    "S": {"item": "minecraft:string"},
                    "W": {"tag": "minecraft:wool"},
                    "A": {"item": "minecraft:amethyst_shard"},
                    "F": {"item": "minecraft:feather"},
                },
                "result": {"item": "hollowchime:hush_charm", "count": 1},
            },
        },
        "cracked_bell.json": {
            "format_version": "1.20.10",
            "minecraft:recipe_shaped": {
                "description": {"identifier": "hollowchime:cracked_bell"},
                "tags": ["crafting_table"],
                "pattern": ["CIC", "CAC", "CCC"],
                "key": {
                    "C": {"item": "minecraft:copper_ingot"},
                    "I": {"item": "minecraft:iron_ingot"},
                    "A": {"item": "minecraft:amethyst_shard"},
                },
                "result": {"item": "hollowchime:cracked_bell", "count": 1},
            },
        },
    }

    wraith_loot = {
        "pools": [
            {
                "rolls": 1,
                "entries": [
                    {"type": "item", "name": "minecraft:amethyst_shard", "weight": 3, "functions": [{"function": "set_count", "count": {"min": 1, "max": 2}}]},
                    {"type": "item", "name": "minecraft:copper_ingot", "weight": 2},
                ],
            }
        ]
    }

    item_texture = {
        "resource_pack_name": "hollowchime",
        "texture_name": "atlas.items",
        "texture_data": {
            "hollowchime_tuning_chime": {"textures": "textures/items/tuning_chime"},
            "hollowchime_hush_charm": {"textures": "textures/items/hush_charm"},
        },
    }

    terrain_texture = {
        "resource_pack_name": "hollowchime",
        "texture_name": "atlas.terrain",
        "padding": 8,
        "num_mip_levels": 4,
        "texture_data": {
            "hollowchime_cracked_bell": {"textures": "textures/blocks/cracked_bell"},
            "hollowchime_cracked_bell_top": {"textures": "textures/blocks/cracked_bell_top"},
        },
    }

    lang = "\n".join([
        "entity.hollowchime:chime_wraith.name=Bell Wraith",
        "item.spawn_egg.entity.hollowchime:chime_wraith.name=Spawn Bell Wraith",
        "item.hollowchime:tuning_chime=Copper Tuning Chime",
        "item.hollowchime:hush_charm=Hush Charm",
        "tile.hollowchime:cracked_bell.name=Cracked Bronze Bell",
    ]) + "\n"

    icon_bytes = png_bytes(icon_256)
    files = {
        # Behavior Pack
        "HollowChime_BP/manifest.json": json.dumps(bp_manifest, indent=2).encode(),
        "HollowChime_BP/pack_icon.png": icon_bytes,
        "HollowChime_BP/scripts/main.js": MAIN_JS.encode(),
        "HollowChime_BP/entities/chime_wraith.json": json.dumps(wraith_bp, indent=2).encode(),
        "HollowChime_BP/items/tuning_chime.json": json.dumps(tuning_chime_item, indent=2).encode(),
        "HollowChime_BP/items/hush_charm.json": json.dumps(hush_charm_item, indent=2).encode(),
        "HollowChime_BP/blocks/cracked_bell.json": json.dumps(cracked_bell_block, indent=2).encode(),
        "HollowChime_BP/loot_tables/entities/chime_wraith.json": json.dumps(wraith_loot, indent=2).encode(),
        # Resource Pack
        "HollowChime_RP/manifest.json": json.dumps(rp_manifest, indent=2).encode(),
        "HollowChime_RP/pack_icon.png": icon_bytes,
        "HollowChime_RP/entity/chime_wraith.entity.json": json.dumps(wraith_rp, indent=2).encode(),
        "HollowChime_RP/models/entity/chime_wraith.geo.json": json.dumps(make_wraith_geo(), indent=2).encode(),
        "HollowChime_RP/sounds/sound_definitions.json": json.dumps(sound_defs, indent=2).encode(),
        "HollowChime_RP/textures/item_texture.json": json.dumps(item_texture, indent=2).encode(),
        "HollowChime_RP/textures/terrain_texture.json": json.dumps(terrain_texture, indent=2).encode(),
        "HollowChime_RP/texts/en_US.lang": lang.encode(),
        "HollowChime_RP/texts/languages.json": json.dumps(["en_US"]).encode(),
        "HollowChime_RP/textures/entity/chime_wraith.png": (ASSETS / "textures/entity/chime_wraith.png").read_bytes(),
        "HollowChime_RP/textures/items/tuning_chime.png": (ASSETS / "textures/item/tuning_chime.png").read_bytes(),
        "HollowChime_RP/textures/items/hush_charm.png": (ASSETS / "textures/item/hush_charm.png").read_bytes(),
        "HollowChime_RP/textures/blocks/cracked_bell.png": (ASSETS / "textures/block/cracked_bell.png").read_bytes(),
        "HollowChime_RP/textures/blocks/cracked_bell_top.png": (ASSETS / "textures/block/cracked_bell_top.png").read_bytes(),
    }
    for name, obj in recipes.items():
        files[f"HollowChime_BP/recipes/{name}"] = json.dumps(obj, indent=2).encode()
    for s in ["hollow_toll", "cracked_bell_ring", "echo_whisper", "chime_pulse", "wraith_vanish", "heartbeat_low"]:
        files[f"HollowChime_RP/sounds/hollowchime/{s}.ogg"] = (ASSETS / f"sounds/{s}.ogg").read_bytes()

    with zipfile.ZipFile(PACK_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, data in sorted(files.items()):
            zf.writestr(rel, data)

    # Also emit JS file briefly to syntax check with node
    js_check = OUT_DIR / "_check_main.js"
    js_check.write_text(MAIN_JS)
    print(f"Built {PACK_PATH} ({PACK_PATH.stat().st_size} bytes, {len(files)} files)")


if __name__ == "__main__":
    main()
