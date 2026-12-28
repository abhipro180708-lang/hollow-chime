package dev.apexdrive.registry;

import dev.apexdrive.ApexDrive;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;

public final class ModSounds {
    public static final SoundEvent TRANSFORM_IN = registerSound("transform_in");
    public static final SoundEvent TRANSFORM_OUT = registerSound("transform_out");
    public static final SoundEvent NITRO_BOOST = registerSound("nitro_boost");
    public static final SoundEvent ENGINE_HUM = registerSound("engine_hum");
    public static final SoundEvent WRENCH_CLANK = registerSound("wrench_clank");
    public static final SoundEvent REFUEL = registerSound("refuel");
    public static final SoundEvent MISSILE_LAUNCH = registerSound("missile_launch");
    public static final SoundEvent CANNON_BOOM = registerSound("cannon_boom");
    public static final SoundEvent PLASMA_FIRE = registerSound("plasma_fire");
    public static final SoundEvent RAPID_SHOT = registerSound("rapid_shot");

    private ModSounds() {
    }

    private static SoundEvent registerSound(String path) {
        Identifier id = Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, path);
        return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id));
    }

    public static void register() {
    }
}
