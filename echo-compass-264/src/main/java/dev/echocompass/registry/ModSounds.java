package dev.echocompass.registry;

import dev.echocompass.EchoCompassMod;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;

public final class ModSounds {
    public static final SoundEvent SONAR_PING = register("sonar_ping");
    public static final SoundEvent SPAWNER_SENSE = register("spawner_sense");
    public static final SoundEvent MODE_SWITCH = register("mode_switch");
    public static final SoundEvent ANCHOR_BIND = register("anchor_bind");

    private ModSounds() {}

    private static SoundEvent register(String name) {
        Identifier id = EchoCompassMod.id(name);
        return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id));
    }

    public static void init() {}
}
