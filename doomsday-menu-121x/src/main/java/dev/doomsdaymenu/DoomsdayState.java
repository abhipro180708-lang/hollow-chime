package dev.doomsdaymenu;

import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Properties;
import java.util.Random;

public final class DoomsdayState {
    private static boolean themeEnabled = true;
    private static boolean audioEnabled = true;
    private static boolean renderingTitleScreen = false;

    public static boolean isRenderingTitleScreen() {
        return renderingTitleScreen;
    }

    public static void setRenderingTitleScreen(boolean value) {
        renderingTitleScreen = value;
    }

    private static final String[] SPLASHES = {
            "THE EMERALD REIGN BEGINS",
            "MULTIVERSE FRACTURED",
            "RISE, SOVEREIGN",
            "FORGED IN OBSIDIAN",
            "DOOMSDAY APPROACHES",
            "NO REALM IS SAFE",
            "THE GREEN DAWN RISES"
    };
    private static String currentSplash = SPLASHES[0];

    private static final Path CONFIG_PATH = FabricLoader.getInstance()
            .getConfigDir().resolve("doomsdaymenu.properties");

    private DoomsdayState() {}

    public static void load() {
        currentSplash = SPLASHES[new Random().nextInt(SPLASHES.length)];
        if (!Files.exists(CONFIG_PATH)) {
            save();
            return;
        }
        Properties p = new Properties();
        try (InputStream in = Files.newInputStream(CONFIG_PATH)) {
            p.load(in);
            themeEnabled = Boolean.parseBoolean(p.getProperty("themeEnabled", "true"));
            audioEnabled = Boolean.parseBoolean(p.getProperty("audioEnabled", "true"));
        } catch (IOException ignored) {}
    }

    public static void save() {
        Properties p = new Properties();
        p.setProperty("themeEnabled", Boolean.toString(themeEnabled));
        p.setProperty("audioEnabled", Boolean.toString(audioEnabled));
        try {
            Files.createDirectories(CONFIG_PATH.getParent());
            try (OutputStream out = Files.newOutputStream(CONFIG_PATH)) {
                p.store(out, "Doomsday Menu Settings");
            }
        } catch (IOException ignored) {}
    }

    public static boolean isThemeEnabled() {
        return themeEnabled;
    }

    public static void toggleTheme() {
        themeEnabled = !themeEnabled;
        save();
    }

    public static boolean isAudioEnabled() {
        return audioEnabled;
    }

    public static void toggleAudio() {
        audioEnabled = !audioEnabled;
        save();
    }

    public static String getSplash() {
        return currentSplash;
    }

    public static void nextSplash() {
        currentSplash = SPLASHES[new Random().nextInt(SPLASHES.length)];
    }
}
