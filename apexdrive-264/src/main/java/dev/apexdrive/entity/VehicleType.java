package dev.apexdrive.entity;

import dev.apexdrive.ApexDrive;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.boss.enderdragon.EnderDragon;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.monster.ElderGuardian;
import net.minecraft.world.entity.monster.warden.Warden;
import net.minecraft.world.entity.player.Player;

import java.util.Locale;

public enum VehicleType {
    BUGGY("buggy", 0.40, 0.66, 40f, 1.15f, 0.56f, 0.88f, 1, false, false, false, 0f, 20, "Twin Spark Rockets"),
    KART("kart", 0.45, 0.78, 34f, 1.0f, 0.48f, 0.68f, 1, false, false, false, 0f, 22, "Turbo Fireball"),
    BIPLANE("biplane", 0.42, 0.72, 34f, 0.6f, 0.35f, 0.96f, 2, true, false, false, 0f, 5, "Wing Autocannon"),
    HYDRO("hydro", 0.24, 0.44, 38f, 0.8f, 0.40f, 0.78f, 1, false, true, false, 0f, 24, "Depth Torpedo"),
    TANK("tank", 0.27, 0.45, 80f, 1.25f, 0.42f, 1.12f, 2, false, false, false, 6f, 36, "Siege Shell"),
    HOVER("hover", 0.44, 0.76, 44f, 1.2f, 0.38f, 0.90f, 2, true, true, true, 0f, 30, "Homing Plasma Missile"),
    CREEPER("creeper", 0.33, 0.56, 48f, 1.1f, 0.48f, 1.05f, 1, false, false, false, 0f, 44, "TNT Cluster Mortar"),
    SPIDER("spider", 0.41, 0.68, 42f, 1.6f, 0.62f, 0.82f, 1, false, false, false, 0f, 18, "Venom Web-Missiles"),
    WOLF("wolf", 0.46, 0.78, 38f, 1.2f, 0.60f, 0.78f, 1, false, false, false, 0f, 20, "Fang-Lock Volley"),
    SLIME("slime", 0.36, 0.60, 44f, 1.4f, 0.88f, 1.02f, 1, false, true, false, 4f, 34, "Seismic Bounce Slam"),
    SKELETON("skeleton", 0.39, 0.64, 36f, 1.1f, 0.52f, 0.84f, 1, false, false, false, 0f, 6, "Bone Ballista"),
    GOLEM("golem", 0.29, 0.48, 72f, 1.25f, 0.44f, 1.18f, 2, false, false, false, 5f, 32, "Shoulder Rockets"),
    ROVER("rover", 0.36, 0.60, 36f, 1.05f, 0.58f, 0.84f, 1, false, false, false, 0f, 9, "Pulse Blaster");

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
    public final int weaponCooldownTicks;
    public final String weaponName;

    VehicleType(
            String id, double baseSpeed, double nitroSpeed, float maxHealth, float stepHeight,
            float jumpStrength, float rideHeight, int fuelBurnInterval, boolean canFly,
            boolean canFloatWater, boolean canFloatLava, float ramDamage,
            int weaponCooldownTicks, String weaponName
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
        this.weaponCooldownTicks = weaponCooldownTicks;
        this.weaponName = weaponName;
    }

    public static VehicleType byId(String id) {
        if (id == null) return ROVER;
        String lower = id.toLowerCase(Locale.ROOT);
        for (VehicleType vt : values()) {
            if (vt.id.equals(lower)) return vt;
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
        return type == EntityTypes.BLAZE || type == EntityTypes.STRIDER || type == EntityTypes.GHAST
                || type == EntityTypes.MAGMA_CUBE || type == EntityTypes.WITHER_SKELETON;
    }

    public static boolean isAquaticMob(EntityType<?> type) {
        return type == EntityTypes.SQUID || type == EntityTypes.GLOW_SQUID || type == EntityTypes.DOLPHIN
                || type == EntityTypes.TURTLE || type == EntityTypes.AXOLOTL || type == EntityTypes.COD
                || type == EntityTypes.SALMON || type == EntityTypes.PUFFERFISH || type == EntityTypes.TROPICAL_FISH
                || type == EntityTypes.GUARDIAN;
    }

    public static VehicleType fromMob(LivingEntity mob) {
        EntityType<?> t = mob.getType();
        if (t == EntityTypes.CREEPER) return CREEPER;
        if (t == EntityTypes.SPIDER || t == EntityTypes.CAVE_SPIDER) return SPIDER;
        if (t == EntityTypes.WOLF || t == EntityTypes.FOX || t == EntityTypes.CAT || t == EntityTypes.OCELOT) return WOLF;
        if (t == EntityTypes.SLIME || t == EntityTypes.MAGMA_CUBE) return SLIME;
        if (t == EntityTypes.SKELETON || t == EntityTypes.STRAY || t == EntityTypes.BOGGED || t == EntityTypes.WITHER_SKELETON) return SKELETON;
        if (t == EntityTypes.IRON_GOLEM || t == EntityTypes.SNOW_GOLEM || t == EntityTypes.ZOMBIE || t == EntityTypes.HUSK
                || t == EntityTypes.DROWNED || t == EntityTypes.VILLAGER || t == EntityTypes.WANDERING_TRADER
                || t == EntityTypes.WITCH || t == EntityTypes.PIGLIN || t == EntityTypes.PIGLIN_BRUTE) return GOLEM;
        if (t == EntityTypes.HORSE || t == EntityTypes.DONKEY || t == EntityTypes.MULE || t == EntityTypes.CAMEL
                || t == EntityTypes.LLAMA || t == EntityTypes.TRADER_LLAMA || t == EntityTypes.SKELETON_HORSE
                || t == EntityTypes.ZOMBIE_HORSE) return BUGGY;
        if (t == EntityTypes.PIG || t == EntityTypes.HOGLIN || t == EntityTypes.ZOGLIN || t == EntityTypes.RABBIT
                || t == EntityTypes.ARMADILLO) return KART;
        if (t == EntityTypes.CHICKEN || t == EntityTypes.PARROT || t == EntityTypes.BAT || t == EntityTypes.BEE
                || t == EntityTypes.ALLAY || t == EntityTypes.VEX) return BIPLANE;
        if (isAquaticMob(t)) return HYDRO;
        if (t == EntityTypes.COW || t == EntityTypes.MOOSHROOM || t == EntityTypes.RAVAGER || t == EntityTypes.SNIFFER
                || t == EntityTypes.POLAR_BEAR || t == EntityTypes.PANDA) return TANK;
        if (t == EntityTypes.PHANTOM || t == EntityTypes.BLAZE || t == EntityTypes.GHAST || t == EntityTypes.STRIDER
                || t == EntityTypes.SHULKER || t == EntityTypes.BREEZE || t == EntityTypes.ENDERMAN) return HOVER;
        return ROVER;
    }
}
