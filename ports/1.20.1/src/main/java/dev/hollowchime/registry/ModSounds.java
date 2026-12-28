package dev.hollowchime.registry;

import dev.hollowchime.HollowChimeMod;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.SoundEvent;
import net.minecraft.util.Identifier;

public final class ModSounds {
    public static final SoundEvent HOLLOW_TOLL = register("hollow_toll");
    public static final SoundEvent CRACKED_BELL_RING = register("cracked_bell_ring");
    public static final SoundEvent ECHO_WHISPER = register("echo_whisper");
    public static final SoundEvent CHIME_PULSE = register("chime_pulse");
    public static final SoundEvent WRAITH_VANISH = register("wraith_vanish");
    public static final SoundEvent HEARTBEAT_LOW = register("heartbeat_low");

    private ModSounds() {}

    private static SoundEvent register(String name) {
        Identifier id = HollowChimeMod.id(name);
        return Registry.register(Registries.SOUND_EVENT, id, SoundEvent.of(id));
    }

    public static void init() {
        // Trigger static initialization
    }
}
