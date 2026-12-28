# Hollow Chime (Fabric 1.21.1)

An original **acoustic-memory horror mod** for Minecraft Java Edition **1.21.1** (Fabric).

- **100% original code, textures, 3D model, and synthesized Ogg Vorbis audio.**
- **Lightweight & mobile-friendly** (runs smoothly on PC as well as Android Java launchers such as Zalith Launcher and PojavLauncher).
- **License:** MIT

## Build

```bash
gradle build
```

Output JAR: `build/libs/hollowchime-1.0.0.jar`

## Assets & Audio Regeneration

- `tools/generate_assets.py` — regenerates item, block, and entity textures.
- `tools/generate_audio.py` — synthesizes all 6 original `.ogg` sound effects using Python stdlib + `oggenc`.

See [PUBLISHING_GUIDE.md](PUBLISHING_GUIDE.md) for CurseForge & Modrinth metadata and mobile testing instructions.
