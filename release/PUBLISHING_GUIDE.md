# Hollow Chime — CurseForge & Modrinth Publishing Pack

## 1. Project Details (Copy-Paste)

- **Name:** `Hollow Chime`
- **Mod ID:** `hollowchime`
- **Version:** `1.0.0`
- **Minecraft Version:** `1.21.1`
- **Loader:** `Fabric` (requires **Fabric API**)
- **License:** `MIT`
- **Categories:** `Horror`, `Mobs`, `World/Atmosphere`, `Utility & QoL` (on Modrinth: `Mobs`, `Equipment`, `Adventure`)
- **Environment:** Both Client & Server (`environment: *`)
- **Mod Icon:** Use `curseforge_modrinth_icon.png` (already 512×512 PNG!)
- **Built JAR:** `build/libs/hollowchime-1.0.0.jar` *(upload this file — NOT the `-sources.jar`!)*

---

## 2. Short Summary (1 sentence)

> An original acoustic-memory horror mod where your own noise builds Resonance, replays pitch-shifted echoes behind you, and wakes the Bell Wraith from the dark.

---

## 3. Full Description (Markdown — paste directly into CurseForge & Modrinth)

```markdown
# Hollow Chime

**Don't just hide from the dark. Listen to what answers you.**

**Hollow Chime** is a lightweight, 100% original **acoustic-memory horror mod** built for Minecraft **1.21.1 (Fabric)**. Instead of copying generic loud stalker mods, Hollow Chime turns **your own footsteps, mining, and silence** into the threat.

---

### Core Features

- **Resonance System:** Sprinting at night, mining deep underground, and lingering in the dark quietly build hidden **Resonance**. Standing still while crouching lets the tension fade.
- **Delayed Echo Mimicry:** As Resonance rises, your own recent footsteps and mining sounds **replay 3–6 seconds later behind you**, shifted lower in pitch and distance.
- **Safe Atmosphere Escalation:** Four seamless stages — *Silence*, *Echoes*, *The Answer*, and *The Toll* — featuring custom synthesized **original Ogg Vorbis audio** (distant bronze bell tolls, breathy whispers, muffled heartbeat), darkness pulses, and **safe torch snuffing** (torches drop cleanly instead of griefing your base).
- **The Bell Wraith (Original Entity):** A hovering oxidized-bronze **belfry-cage spectre** housing a glowing swinging pendulum core.
  - **Watcher Mode (Stage 2):** Stands motionless at the edge of your vision and dissolves into ash the moment you stare directly at it.
  - **Stalker Mode (Stage 3):** Hunts by sound! Crouching silently confuses it, while running draws it straight to you.
- **100% Original Audio & Assets:** Every sound effect and texture in Hollow Chime was created from scratch with zero third-party copyrighted assets.

---

### Craftable Items & Block

1. **Copper Tuning Chime** (`Copper Ingot` + `Amethyst Shard` + `String`)
   - Right-click to ring a clear crystalline chime that reads your Resonance tension by pitch and **banishes any nearby Bell Wraith** in a burst of pale rings.
2. **Hush Charm** (`Wool` + `Amethyst Shard` + `String` + `Feather`)
   - Passive stealth charm. Keep it in your inventory or offhand to cut Resonance buildup by **60%**.
3. **Cracked Bronze Bell** (`Copper Ingot` + `Iron Ingot` + `Amethyst Shard`)
   - A cursed decorative bell block. Right-click it to toll the cracked bell early and surge Resonance!

---

### Testing / Showcase Commands

- `/hollowchime status` — Check your Resonance level and Stage
- `/hollowchime stage <0|1|2|3>` — Jump directly to any horror stage
- `/hollowchime summon [watcher|stalker]` — Spawn a Bell Wraith nearby
- `/hollowchime bell` — Trigger the distant hollow toll and darkness pulse
- `/hollowchime reset` — Clear Resonance and dispel nearby Wraiths

---

### Compatibility & Performance

- Lightweight & mobile-friendly (smooth on **PC** and **Android launchers like Zalith Launcher / PojavLauncher**).
- Requires **Fabric Loader >= 0.16.0** and **Fabric API**.
- **MIT License** — safe to include in horror modpacks!
```

---

## 4. Android (Zalith Launcher / PojavLauncher) Testing Steps

1. Phone mein **Zalith Launcher** (ya PojavLauncher) kholo.
2. Ek **Fabric 1.21.1** profile banao aur **Fabric API (1.21.1)** install karo.
3. `hollowchime-1.0.0.jar` file ko launcher ke `mods` folder mein copy karo.
4. Game launch karo aur naya world banao (Creative ya Survival).
5. Chat khol kar try karo:
   - `/hollowchime stage 2` — Echoes & Watcher Bell Wraith test karne ke liye
   - `/hollowchime summon stalker` — Direct Stalker Bell Wraith dekhne ke liye
   - `/hollowchime bell` — Deep custom hollow bell + darkness effect sunne ke liye
   - Creative tab **Hollow Chime** se **Copper Tuning Chime**, **Hush Charm**, aur **Cracked Bronze Bell** nikal kar use karo!
   - *Headphones laga kar test karna, echoes piche se feel honge!*

---

## 5. Upload Checklist (CurseForge & Modrinth)

- [ ] Modrinth: `https://modrinth.com` -> Dashboard -> Create Project -> Upload `build/libs/hollowchime-1.0.0.jar`
- [ ] CurseForge: `https://authors.curseforge.com` -> Create Project -> Upload `build/libs/hollowchime-1.0.0.jar`
- [ ] Upload `curseforge_modrinth_icon.png` as the project icon
- [ ] Mark **Fabric API** as a *Required Dependency*
- [ ] Add 2–4 real in-game screenshots (Bell Wraith at night, Cracked Bronze Bell glowing, using the Tuning Chime) before final release for maximum downloads!
