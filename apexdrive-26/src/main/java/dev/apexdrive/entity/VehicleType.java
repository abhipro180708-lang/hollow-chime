package dev.apexdrive.entity;

import dev.apexdrive.ApexDrive;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.boss.enderdragon.EnderDragon;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.monster.ElderGuardian;
import net.minecraft.world.entity.monster.warden.Warden;
import net.minecraft.world.entity.player.Player;

import java.util.Locale;

public enum VehicleType {
    BUGGY(
            "buggy",
            0.40, 0.66,
            40.0f, 1.15f, 0.56f, 0.88f,
            1, false, false, false, 0.0f
    ),
    KART(
            "kart",
            0.45, 0.78,
            32.0f, 1.0f, 0.48f, 0.68f,
            1, false, false, false, 0.0f
    ),
    BIPLANE(
            "biplane",
            0.42, 0.72,
            34.0f, 0.6f, 0.35f, 0.96f,
            2, true, false, false, 0.0f
    ),
    HYDRO(
            "hydro",
            0.24, 0.44,
            38.0f, 0.8f, 0.40f, 0.78f,
            1, false, true, false, 0.0f
    ),
    TANK(
            "tank",
            0.27, 0.45,
            80.0f, 1.25f, 0.42f, 1.12f,
            2, false, false, false, 6.0f
    ),
    HOVER(
            "hover",
            0.44, 0.76,
            42.0f, 1.2f, 0.38f, 0.90f,
            2, true, true, true, 0.0f
    ),
    ROVER(
            "rover",
            0.35, 0.58,
            36.0f, 1.05f, 0.60f, 0.84f,
            1, false, false, false, 0.0f
    );

    public final String id;
    public final String translationKey;
    public final Identifier texture;
    public final double baseSpeed;
    public final double nitroSpeed;
    public final float maxHealth;
    public final float stepHeight;
    public final float jumpStrength;
    public final float rideHeight;
    public final int fuelBurnInterval;
    public final boolean canFly;
    public final boolean canFloatWater;
    public final boolean canFloatLava;
    public final float ramDamage;

    VehicleType(
            String id,
            double baseSpeed,
            double nitroSpeed,
            float maxHealth,
            float stepHeight,
            float jumpStrength,
            float rideHeight,
            int fuelBurnInterval,
            boolean canFly,
            boolean canFloatWater,
            boolean canFloatLava,
            float ramDamage
    ) {
        this.id = id;
        this.translationKey = "vehicle." + ApexDrive.MOD_ID + "." + id;
        this.texture = Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "textures/entity/" + id + ".png");
        this.baseSpeed = baseSpeed;
        this.nitroSpeed = nitroSpeed;
        this.maxHealth = maxHealth;
        this.stepHeight = stepHeight;
        this.jumpStrength = jumpStrength;
        this.rideHeight = rideHeight;
        this.fuelBurnInterval = fuelBurnInterval;
        this.canFly = canFly;
        this.canFloatWater = canFloatWater;
        this.canFloatLava = canFloatLava;
        this.ramDamage = ramDamage;
    }

    public static VehicleType byId(String id) {
        if (id == null) {
            return ROVER;
        }
        String lower = id.toLowerCase(Locale.ROOT);
        for (VehicleType vt : values()) {
            if (vt.id.equals(lower)) {
                return vt;
            }
        }
        return ROVER;
    }

    public static boolean isBlockedTarget(LivingEntity entity) {
        return entity instanceof Player
                || entity instanceof ApexVehicleEntity
                || entity instanceof EnderDragon
                || entity instanceof WitherBoss
                || entity instanceof Warden
                || entity instanceof ElderGuardian
                || entity instanceof ArmorStand
                || !entity.isAlive();
    }

    public static boolean isFireproofMob(EntityType<?> type) {
        return type == EntityType.BLAZE
                || type == EntityType.STRIDER
                || type == EntityType.GHAST
                || type == EntityType.MAGMA_CUBE
                || type == EntityType.WITHER_SKELETON;
    }

    public static boolean isAquaticMob(EntityType<?> type) {
        return type == EntityType.SQUID
                || type == EntityType.GLOW_SQUID
                || type == EntityType.DOLPHIN
                || type == EntityType.TURTLE
                || type == EntityType.AXOLOTL
                || type == EntityType.COD
                || type == EntityType.SALMON
                || type == EntityType.PUFFERFISH
                || type == EntityType.TROPICAL_FISH
                || type == EntityType.GUARDIAN;
    }

    public static VehicleType fromMob(LivingEntity mob) {
        EntityType<?> type = mob.getType();
        if (type == EntityType.HORSE
                || type == EntityType.DONKEY
                || type == EntityType.MULE
                || type == EntityType.CAMEL
                || type == EntityType.LLAMA
                || type == EntityType.TRADER_LLAMA
                || type == EntityType.SKELETON_HORSE
                || type == EntityType.ZOMBIE_HORSE) {
            return BUGGY;
        }
        if (type == EntityType.PIG
                || type == EntityType.RABBIT
                || type == EntityType.CAT
                || type == EntityType.OCELOT
                || type == EntityType.ARMADILLO) {
            return KART;
        }
        if (type == EntityType.CHICKEN
                || type == EntityType.PARROT
                || type == EntityType.BAT
                || type == EntityType.BEE
                || type == EntityType.ALLAY
                || type == EntityType.VEX) {
            return BIPLANE;
        }
        if (isAquaticMob(type)) {
            return HYDRO;
        }
        if (type == EntityType.COW
                || type == EntityType.MOOSHROOM
                || type == EntityType.RAVAGER
                || type == EntityType.IRON_GOLEM
                || type == EntityType.HOGLIN
                || type == EntityType.ZOGLIN
                || type == EntityType.SNIFFER
                || type == EntityType.POLAR_BEAR
                || type == EntityType.PANDA) {
            return TANK;
        }
        if (type == EntityType.PHANTOM
                || type == EntityType.BLAZE
                || type == EntityType.GHAST
                || type == EntityType.STRIDER
                || type == EntityType.SHULKER
                || type == EntityType.BREEZE
                || type == EntityType.ENDERMAN) {
            return HOVER;
        }
        return ROVER;
    }
}
