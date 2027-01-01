package dev.apexboost;

import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.CloudStatus;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Options;
import net.minecraft.server.level.ParticleStatus;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Runtime state, zero-allocation frame metrics, vanilla option backup/restore,
 * and simple JSON persistence (config/apexboost.json) for ApexBoost.
 */
public final class ApexBoostState {
    private static final Path CONFIG_PATH = FabricLoader.getInstance().getConfigDir().resolve("apexboost.json");
    private static final Pattern PRESET_PATTERN = Pattern.compile("\"preset\"\\s*:\\s*\"([A-Za-z_]+)\"");
    private static final Pattern HUD_PATTERN = Pattern.compile("\"showHud\"\\s*:\\s*(true|false)");

    private static volatile ApexBoostPreset preset = ApexBoostPreset.BALANCED;
    private static volatile boolean showHud = true;

    // Backup of player's original vanilla options so switching to OFF restores them cleanly
    private static boolean hasBackup = false;
    private static double backupEntityDist = 1.0;
    private static boolean backupEntityShadows = true;
    private static CloudStatus backupCloudStatus = CloudStatus.FANCY;
    private static ParticleStatus backupParticles = ParticleStatus.ALL;
    private static int backupBiomeBlend = 2;
    private static int backupWeatherRadius = 10;

    // Per-tick & per-second counters (primitive fields = zero GC pressure)
    private static int particlesThisTick = 0;
    private static int entitiesCulledWindow = 0;
    private static int blockEntitiesCulledWindow = 0;
    private static int particlesCulledWindow = 0;
    private static int lastCulledPerSec = 0;
    private static int tickCounter = 0;

    // Rolling FPS ring buffer for real 1% low readout (fixed size, zero allocation)
    private static final int FPS_SAMPLES = 60;
    private static final int[] fpsHistory = new int[FPS_SAMPLES];
    private static final int[] fpsScratch = new int[FPS_SAMPLES];
    private static int fpsWriteIdx = 0;
    private static int fpsCount = 0;
    private static int cachedLowFps = 0;

    private ApexBoostState() {}

    public static ApexBoostPreset getPreset() {
        return preset;
    }

    public static boolean isEnabled() {
        return preset != ApexBoostPreset.OFF;
    }

    public static boolean isHudVisible() {
        return showHud;
    }

    public static void toggleHud() {
        showHud = !showHud;
        saveConfig();
    }

    public static void cyclePreset(Minecraft mc) {
        setPreset(preset.next(), mc);
    }

    public static void setPreset(ApexBoostPreset next, Minecraft mc) {
        if (next == null) next = ApexBoostPreset.BALANCED;
        preset = next;
        applyOptions(mc, next);
        saveConfig();
    }

    public static void applyCurrentPresetIfReady(Minecraft mc) {
        if (mc != null && mc.options != null && preset != ApexBoostPreset.OFF) {
            applyOptions(mc, preset);
        }
    }

    private static void applyOptions(Minecraft mc, ApexBoostPreset target) {
        if (mc == null || mc.options == null) return;
        Options opts = mc.options;
        try {
            if (target == ApexBoostPreset.OFF) {
                if (hasBackup) {
                    opts.entityDistanceScaling().set(backupEntityDist);
                    opts.entityShadows().set(backupEntityShadows);
                    opts.cloudStatus().set(backupCloudStatus);
                    opts.particles().set(backupParticles);
                    opts.biomeBlendRadius().set(backupBiomeBlend);
                    opts.weatherRadius().set(backupWeatherRadius);
                    hasBackup = false;
                }
                return;
            }
            if (!hasBackup) {
                backupEntityDist = opts.entityDistanceScaling().get();
                backupEntityShadows = opts.entityShadows().get();
                backupCloudStatus = opts.cloudStatus().get();
                backupParticles = opts.particles().get();
                backupBiomeBlend = opts.biomeBlendRadius().get();
                backupWeatherRadius = opts.weatherRadius().get();
                hasBackup = true;
            }
            opts.entityDistanceScaling().set(target.entityDistanceScaling);
            opts.entityShadows().set(target.entityShadows);
            opts.cloudStatus().set(switch (target.cloudLevel) {
                case 0 -> CloudStatus.OFF;
                case 1 -> CloudStatus.FAST;
                default -> CloudStatus.FANCY;
            });
            opts.particles().set(switch (target.particleLevel) {
                case 2 -> ParticleStatus.MINIMAL;
                case 1 -> ParticleStatus.DECREASED;
                default -> ParticleStatus.ALL;
            });
            opts.biomeBlendRadius().set(target.biomeBlendRadius);
            opts.weatherRadius().set(target.weatherRadius);
        } catch (Throwable ignored) {
            // Never crash on unexpected option clamping or third-party options mod hooks
        }
    }

    public static boolean allowParticleSpawn(double distSq) {
        ApexBoostPreset p = preset;
        if (p == ApexBoostPreset.OFF) return true;
        if (distSq > p.particleCullDistSq || particlesThisTick >= p.maxParticlesPerTick) {
            particlesCulledWindow++;
            return false;
        }
        particlesThisTick++;
        return true;
    }

    public static void recordEntityCulled() {
        entitiesCulledWindow++;
    }

    public static void recordBlockEntityCulled() {
        blockEntitiesCulledWindow++;
    }

    public static void onClientTick(Minecraft mc) {
        particlesThisTick = 0;
        tickCounter++;
        // Roll counters & sample FPS every 10 ticks (~0.5s)
        if (tickCounter % 10 == 0) {
            int total = entitiesCulledWindow + blockEntitiesCulledWindow + particlesCulledWindow;
            lastCulledPerSec = total * 2;
            entitiesCulledWindow = 0;
            blockEntitiesCulledWindow = 0;
            particlesCulledWindow = 0;

            int fps = mc.getFps();
            if (fps > 0) {
                fpsHistory[fpsWriteIdx] = fps;
                fpsWriteIdx = (fpsWriteIdx + 1) % FPS_SAMPLES;
                if (fpsCount < FPS_SAMPLES) fpsCount++;
                computeLowFps();
            }
        }
    }

    private static void computeLowFps() {
        if (fpsCount == 0) {
            cachedLowFps = 0;
            return;
        }
        System.arraycopy(fpsHistory, 0, fpsScratch, 0, fpsCount);
        Arrays.sort(fpsScratch, 0, fpsCount);
        // Bottom ~5% sample approximates smooth 1% low without single-frame spike noise
        int idx = Math.max(0, (int) (fpsCount * 0.05));
        cachedLowFps = fpsScratch[idx];
    }

    public static int getLastCulledPerSec() {
        return lastCulledPerSec;
    }

    public static int getLowFps() {
        return cachedLowFps;
    }

    public static int getRamPercent() {
        Runtime rt = Runtime.getRuntime();
        long max = rt.maxMemory();
        if (max <= 0) return 0;
        long used = rt.totalMemory() - rt.freeMemory();
        return (int) Math.min(100L, Math.max(0L, (used * 100L) / max));
    }

    /** Explicit manual RAM trim invoked by player hotkey (never called automatically). */
    public static long trimMemoryMb() {
        Runtime rt = Runtime.getRuntime();
        long before = rt.totalMemory() - rt.freeMemory();
        System.gc();
        long after = rt.totalMemory() - rt.freeMemory();
        return Math.max(0L, (before - after) / (1024L * 1024L));
    }

    public static void loadConfig() {
        try {
            if (!Files.exists(CONFIG_PATH)) {
                saveConfig();
                return;
            }
            String text = Files.readString(CONFIG_PATH, StandardCharsets.UTF_8);
            Matcher pm = PRESET_PATTERN.matcher(text);
            if (pm.find()) {
                preset = ApexBoostPreset.byId(pm.group(1));
            }
            Matcher hm = HUD_PATTERN.matcher(text);
            if (hm.find()) {
                showHud = Boolean.parseBoolean(hm.group(1));
            }
        } catch (IOException ignored) {
        }
    }

    public static void saveConfig() {
        try {
            Files.createDirectories(CONFIG_PATH.getParent());
            String json = "{\n"
                    + "  \"preset\": \"" + preset.id + "\",\n"
                    + "  \"showHud\": " + showHud + "\n"
                    + "}\n";
            Files.writeString(CONFIG_PATH, json, StandardCharsets.UTF_8);
        } catch (IOException ignored) {
        }
    }
}
