package dev.doomsdaymenu.client;

import dev.doomsdaymenu.DoomsdayState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;

public final class DoomsdayAudio {
    private static final Identifier THEME_ID = Identifier.fromNamespaceAndPath("doomsdaymenu", "doomsday_theme");
    private static SimpleSoundInstance activeInstance;
    private static int loopCooldown = 0;

    private DoomsdayAudio() {}

    public static void tickMenu() {
        Minecraft mc = Minecraft.getInstance();
        if (!DoomsdayState.isThemeEnabled() || !DoomsdayState.isAudioEnabled()) {
            stop();
            return;
        }
        if (loopCooldown > 0) {
            loopCooldown--;
        }
        boolean playing = activeInstance != null && mc.getSoundManager().isActive(activeInstance);
        if (!playing && loopCooldown <= 0) {
            play(mc);
        }
    }

    private static void play(Minecraft mc) {
        try {
            stop();
            activeInstance = new SimpleSoundInstance(
                    THEME_ID,
                    SoundSource.MUSIC,
                    0.42f,
                    1.0f,
                    RandomSource.create(),
                    true,
                    0,
                    SoundInstance.Attenuation.NONE,
                    0.0, 0.0, 0.0,
                    true
            );
            mc.getSoundManager().play(activeInstance);
            loopCooldown = 20;
        } catch (Throwable ignored) {}
    }

    public static void stop() {
        if (activeInstance != null) {
            try {
                Minecraft.getInstance().getSoundManager().stop(activeInstance);
            } catch (Throwable ignored) {}
            activeInstance = null;
        }
    }
}
