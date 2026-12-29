package dev.apexdrive.entity;

import dev.apexdrive.registry.ModEntities;
import dev.apexdrive.registry.ModItems;
import dev.apexdrive.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.TagValueInput;
import net.minecraft.world.level.storage.TagValueOutput;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.List;

public class ApexVehicleEntity extends Mob {
    public static final int MAX_FUEL = 1000;
    private static final int NITRO_DURATION_TICKS = 45;
    private static final int NITRO_COOLDOWN_TICKS = 80;
    private static final int NITRO_FUEL_COST = 20;

    private static final EntityDataAccessor<String> VEHICLE_TYPE =
            SynchedEntityData.defineId(ApexVehicleEntity.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> FUEL =
            SynchedEntityData.defineId(ApexVehicleEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> NITRO_TICKS =
            SynchedEntityData.defineId(ApexVehicleEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> NITRO_COOLDOWN =
            SynchedEntityData.defineId(ApexVehicleEntity.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Boolean> FIREPROOF_VARIANT =
            SynchedEntityData.defineId(ApexVehicleEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Boolean> AQUATIC_VARIANT =
            SynchedEntityData.defineId(ApexVehicleEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<String> STORED_MOB_NAME =
            SynchedEntityData.defineId(ApexVehicleEntity.class, EntityDataSerializers.STRING);

    private String storedMobId = "";
    private CompoundTag storedMobNbt = new CompoundTag();
    private boolean reverted = false;

    private boolean jumpHeld = false;
    private int moveFuelCounter = 0;
    private int engineSoundTimer = 0;
    private int hudUpdateTimer = 0;
    private int weaponCooldown = 0;

    public float wheelSpin = 0f;
    public float prevWheelSpin = 0f;
    public float propellerSpin = 0f;
    public float prevPropellerSpin = 0f;

    public ApexVehicleEntity(EntityType<? extends Mob> entityType, Level level) {
        super(entityType, level);
        this.setPersistenceRequired();
    }

    public static AttributeSupplier.Builder createVehicleAttributes() {
        return Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 40.0)
                .add(Attributes.MOVEMENT_SPEED, 0.35)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6)
                .add(Attributes.STEP_HEIGHT, 1.0);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(VEHICLE_TYPE, VehicleType.ROVER.id);
        builder.define(FUEL, MAX_FUEL);
        builder.define(NITRO_TICKS, 0);
        builder.define(NITRO_COOLDOWN, 0);
        builder.define(FIREPROOF_VARIANT, false);
        builder.define(AQUATIC_VARIANT, false);
        builder.define(STORED_MOB_NAME, "");
    }

    @Override
    protected void registerGoals() {
    }

    public VehicleType getVehicleType() {
        return VehicleType.byId(this.entityData.get(VEHICLE_TYPE));
    }

    public void setVehicleType(VehicleType type) {
        this.entityData.set(VEHICLE_TYPE, type.id);
        AttributeInstance maxHp = this.getAttribute(Attributes.MAX_HEALTH);
        if (maxHp != null) {
            maxHp.setBaseValue(type.maxHealth);
            this.setHealth(type.maxHealth);
        }
        AttributeInstance step = this.getAttribute(Attributes.STEP_HEIGHT);
        if (step != null) {
            step.setBaseValue(type.stepHeight);
        }
    }

    public int getFuel() {
        return this.entityData.get(FUEL);
    }

    public void setFuel(int value) {
        this.entityData.set(FUEL, Math.clamp(value, 0, MAX_FUEL));
    }

    public int getFuelPercent() {
        return Math.round((getFuel() / (float) MAX_FUEL) * 100.0f);
    }

    public int getNitroTicks() {
        return this.entityData.get(NITRO_TICKS);
    }

    public int getNitroCooldown() {
        return this.entityData.get(NITRO_COOLDOWN);
    }

    public boolean isFireproofVariant() {
        return this.entityData.get(FIREPROOF_VARIANT);
    }

    public boolean isAquaticVariant() {
        return this.entityData.get(AQUATIC_VARIANT);
    }

    public String getStoredMobName() {
        return this.entityData.get(STORED_MOB_NAME);
    }

    public void setJumpHeld(boolean held) {
        this.jumpHeld = held;
    }

    public void captureFromMob(LivingEntity mob) {
        VehicleType type = VehicleType.fromMob(mob);
        this.setVehicleType(type);
        this.setFuel(MAX_FUEL);
        this.entityData.set(FIREPROOF_VARIANT, VehicleType.isFireproofMob(mob.getType()) || type == VehicleType.HOVER);
        this.entityData.set(AQUATIC_VARIANT, VehicleType.isAquaticMob(mob.getType()) || type == VehicleType.HYDRO);

        Identifier mobId = BuiltInRegistries.ENTITY_TYPE.getKey(mob.getType());
        this.storedMobId = mobId.toString();

        TagValueOutput out = TagValueOutput.createWithContext(ProblemReporter.DISCARDING, mob.registryAccess());
        mob.saveWithoutId(out);
        CompoundTag nbt = out.buildResult();
        nbt.remove("UUID");
        nbt.remove("Pos");
        nbt.remove("Motion");
        nbt.remove("Rotation");
        nbt.remove("Passengers");
        nbt.remove("PortalCooldown");
        nbt.remove("Leash");
        this.storedMobNbt = nbt;

        String displayName = mob.hasCustomName() && mob.getCustomName() != null
                ? mob.getCustomName().getString()
                : mob.getType().getDescription().getString();
        this.entityData.set(STORED_MOB_NAME, displayName);

        this.setPos(mob.getX(), mob.getY(), mob.getZ());
        this.setYRot(mob.getYRot());
        this.setYBodyRot(mob.getYRot());
        this.setYHeadRot(mob.getYRot());
    }

    public void initStandalone(VehicleType type) {
        this.setVehicleType(type);
        this.setFuel(MAX_FUEL);
        this.entityData.set(FIREPROOF_VARIANT, type == VehicleType.HOVER);
        this.entityData.set(AQUATIC_VARIANT, type == VehicleType.HYDRO);
        this.storedMobId = "";
        this.storedMobNbt = new CompoundTag();
        this.entityData.set(STORED_MOB_NAME, "Spawned");
    }

    public void triggerNitro(Player rider) {
        if (this.level().isClientSide()) {
            return;
        }
        if (this.getNitroTicks() > 0 || this.getNitroCooldown() > 0) {
            return;
        }
        if (this.getFuel() < NITRO_FUEL_COST) {
            rider.sendOverlayMessage(Component.literal("§cLow Fuel! Right-click vehicle with Coal / Redstone / Blaze Powder."));
            return;
        }
        this.setFuel(this.getFuel() - NITRO_FUEL_COST);
        this.entityData.set(NITRO_TICKS, NITRO_DURATION_TICKS);
        this.entityData.set(NITRO_COOLDOWN, NITRO_COOLDOWN_TICKS);
        this.level().playSound(null, this.getX(), this.getY(), this.getZ(),
                ModSounds.NITRO_BOOST, SoundSource.NEUTRAL, 0.9f, 0.95f + this.random.nextFloat() * 0.15f);
        if (this.level() instanceof ServerLevel sw) {
            sw.sendParticles(ParticleTypes.FLAME, this.getX(), this.getY() + 0.5, this.getZ(), 18, 0.4, 0.25, 0.4, 0.08);
            sw.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, this.getX(), this.getY() + 0.4, this.getZ(), 10, 0.35, 0.2, 0.35, 0.05);
        }
    }

    public int getWeaponCooldown() {
        return this.weaponCooldown;
    }

    public void fireWeapon(Player rider) {
        if (this.level().isClientSide() || !(this.level() instanceof ServerLevel sw)) {
            return;
        }
        if (this.weaponCooldown > 0) {
            return;
        }
        VehicleType type = getVehicleType();
        int fuelCost = type.weaponCooldownTicks <= 9 ? 2 : 5;
        if (this.getFuel() < fuelCost) {
            rider.sendOverlayMessage(Component.literal("§cLow Fuel for weapons! Refuel with Coal / Redstone / Blaze Powder."));
            return;
        }
        this.setFuel(this.getFuel() - fuelCost);
        this.weaponCooldown = type.weaponCooldownTicks;

        Vec3 aim = rider.getViewVector(1.0f).normalize();
        Vec3 right = aim.cross(new Vec3(0.0, 1.0, 0.0));
        if (right.lengthSqr() < 1.0E-4) {
            right = new Vec3(1.0, 0.0, 0.0);
        } else {
            right = right.normalize();
        }
        Vec3 muzzle = new Vec3(this.getX(), this.getY() + Math.max(0.85, type.rideHeight * 0.9), this.getZ())
                .add(aim.scale(1.65));

        switch (type) {
            case BUGGY -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.ROCKET, muzzle.add(right.scale(-0.65)), aim.scale(1.15), 6f, 2.2f, 70, false, false, false);
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.ROCKET, muzzle.add(right.scale(0.65)), aim.scale(1.15), 6f, 2.2f, 70, false, false, false);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.MISSILE_LAUNCH, SoundSource.NEUTRAL, 0.9f, 1.1f);
            }
            case KART -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.FIREBALL, muzzle, aim.scale(1.05).add(0, 0.08, 0), 7f, 2.2f, 65, false, true, false);
                Vec3 boost = new Vec3(aim.x, 0.0, aim.z);
                if (boost.lengthSqr() > 1.0E-4) {
                    this.setDeltaMovement(this.getDeltaMovement().add(boost.normalize().scale(0.28)));
                }
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.MISSILE_LAUNCH, SoundSource.NEUTRAL, 0.85f, 1.25f);
            }
            case BIPLANE -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.LASER, muzzle.add(right.scale(-1.15)), aim.scale(1.65), 4f, 1.1f, 55, false, false, false);
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.LASER, muzzle.add(right.scale(1.15)), aim.scale(1.65), 4f, 1.1f, 55, false, false, false);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.RAPID_SHOT, SoundSource.NEUTRAL, 0.7f, 1.2f);
            }
            case HYDRO -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.TORPEDO, muzzle, aim.scale(1.2), 9f, 3.0f, 80, false, false, false);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.MISSILE_LAUNCH, SoundSource.NEUTRAL, 0.9f, 0.9f);
            }
            case TANK -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.CANNON, muzzle.add(0, 0.25, 0), aim.scale(1.08).add(0, 0.12, 0), 16f, 3.8f, 90, false, true, false);
                this.setDeltaMovement(this.getDeltaMovement().add(aim.scale(-0.18).multiply(1.0, 0.0, 1.0)));
                sw.sendParticles(ParticleTypes.EXPLOSION, muzzle.x, muzzle.y, muzzle.z, 1, 0.15, 0.15, 0.15, 0);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.CANNON_BOOM, SoundSource.NEUTRAL, 1.0f, 0.85f);
            }
            case HOVER -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.PLASMA_HOMING, muzzle, aim.scale(1.05), 14f, 3.0f, 95, true, false, false);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.PLASMA_FIRE, SoundSource.NEUTRAL, 0.95f, 1.05f);
            }
            case CREEPER -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.MORTAR, muzzle.add(0, 0.45, 0), aim.scale(0.95).add(0, 0.30, 0), 12f, 3.6f, 95, false, true, true);
                sw.sendParticles(ParticleTypes.CLOUD, muzzle.x, muzzle.y, muzzle.z, 8, 0.25, 0.25, 0.25, 0.05);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.CANNON_BOOM, SoundSource.NEUTRAL, 1.0f, 1.15f);
            }
            case SPIDER -> {
                Vec3 leftAim = aim.add(right.scale(-0.08)).normalize();
                Vec3 rightAim = aim.add(right.scale(0.08)).normalize();
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.VENOM, muzzle.add(right.scale(-0.6)), leftAim.scale(1.1), 6f, 2.0f, 70, false, false, false);
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.VENOM, muzzle.add(right.scale(0.6)), rightAim.scale(1.1), 6f, 2.0f, 70, false, false, false);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.PLASMA_FIRE, SoundSource.NEUTRAL, 0.85f, 1.35f);
            }
            case WOLF -> {
                for (double spread : new double[]{-0.14, 0.0, 0.14}) {
                    Vec3 dir = aim.add(right.scale(spread)).normalize();
                    spawnProjectile(sw, rider, ApexProjectileEntity.Style.ROCKET, muzzle.add(right.scale(spread * 2.5)), dir.scale(1.3), 5f, 1.7f, 65, false, false, false);
                }
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.RAPID_SHOT, SoundSource.NEUTRAL, 0.9f, 0.95f);
            }
            case SLIME -> {
                Vec3 horiz = new Vec3(aim.x, 0.0, aim.z);
                if (horiz.lengthSqr() > 1.0E-4) {
                    horiz = horiz.normalize().scale(0.45);
                }
                this.setDeltaMovement(horiz.x, 0.65, horiz.z);
                AABB slamBox = this.getBoundingBox().inflate(4.8, 2.2, 4.8);
                List<LivingEntity> targets = sw.getEntitiesOfClass(LivingEntity.class, slamBox, e ->
                        e.isAlive() && e != rider && !(e instanceof ApexVehicleEntity));
                for (LivingEntity target : targets) {
                    target.hurtServer(sw, this.damageSources().mobAttack(this), 10.0f);
                    Vec3 push = target.position().subtract(this.position());
                    if (push.lengthSqr() > 1.0E-4) {
                        push = push.normalize().scale(1.05);
                        target.push(push.x, 0.55, push.z);
                    }
                }
                for (int i = 0; i < 24; i++) {
                    double ang = (Math.PI * 2.0 * i) / 24.0;
                    sw.sendParticles(ParticleTypes.HAPPY_VILLAGER, this.getX() + Math.cos(ang) * 3.0, this.getY() + 0.3, this.getZ() + Math.sin(ang) * 3.0, 2, 0.15, 0.1, 0.15, 0.04);
                }
                sw.sendParticles(ParticleTypes.EXPLOSION, this.getX(), this.getY() + 0.25, this.getZ(), 2, 0.8, 0.2, 0.8, 0.0);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.CANNON_BOOM, SoundSource.NEUTRAL, 0.95f, 1.35f);
            }
            case SKELETON -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.BONE, muzzle, aim.scale(1.85), 6f, 0.9f, 60, false, false, false);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.RAPID_SHOT, SoundSource.NEUTRAL, 0.8f, 1.45f);
            }
            case GOLEM -> {
                Vec3 shoulder = muzzle.add(0, 0.45, 0);
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.ROCKET, shoulder.add(right.scale(-0.95)), aim.scale(1.12), 10f, 2.6f, 80, false, false, false);
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.ROCKET, shoulder.add(right.scale(0.95)), aim.scale(1.12), 10f, 2.6f, 80, false, false, false);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.MISSILE_LAUNCH, SoundSource.NEUTRAL, 1.0f, 0.82f);
            }
            case ROVER -> {
                spawnProjectile(sw, rider, ApexProjectileEntity.Style.LASER, muzzle, aim.scale(1.5), 7f, 1.3f, 60, false, false, false);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.PLASMA_FIRE, SoundSource.NEUTRAL, 0.8f, 1.25f);
            }
        }
    }

    private void spawnProjectile(ServerLevel sw, Player rider, ApexProjectileEntity.Style style,
                                 Vec3 pos, Vec3 vel, float damage, float blastRadius,
                                 int maxLife, boolean homing, boolean gravityArc, boolean cluster) {
        ApexProjectileEntity proj = new ApexProjectileEntity(ModEntities.MISSILE, sw);
        proj.setPos(pos.x, pos.y, pos.z);
        proj.configure(style, rider, vel, damage, blastRadius, maxLife, homing, gravityArc, cluster);
        sw.addFreshEntity(proj);
    }

    public boolean revertToMob(ServerLevel level, @Nullable Player player, boolean dropSaddle) {
        if (reverted) {
            return false;
        }
        reverted = true;

        this.ejectPassengers();

        if (!this.storedMobId.isEmpty()) {
            Identifier id = Identifier.tryParse(this.storedMobId);
            if (id != null && BuiltInRegistries.ENTITY_TYPE.containsKey(id)) {
                EntityType<?> entityType = BuiltInRegistries.ENTITY_TYPE.getValue(id);
                Entity restored = entityType.create(level, EntitySpawnReason.CONVERSION);
                if (restored != null) {
                    if (!this.storedMobNbt.isEmpty()) {
                        ValueInput in = TagValueInput.create(ProblemReporter.DISCARDING, level.registryAccess(), this.storedMobNbt);
                        restored.load(in);
                    }
                    restored.snapTo(this.getX(), this.getY(), this.getZ(), this.getYRot(), 0.0f);
                    level.addFreshEntity(restored);
                }
            }
        }

        if (dropSaddle) {
            ItemStack saddle = new ItemStack(ModItems.APEX_SADDLE);
            if (player != null && player.getInventory().add(saddle)) {
                // Added to inventory cleanly
            } else {
                this.spawnAtLocation(level, saddle);
            }
        }

        level.playSound(null, this.getX(), this.getY(), this.getZ(),
                ModSounds.TRANSFORM_OUT, SoundSource.NEUTRAL, 0.9f, 1.0f);
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, this.getX(), this.getY() + 0.7, this.getZ(), 24, 0.55, 0.45, 0.55, 0.12);
        level.sendParticles(ParticleTypes.CLOUD, this.getX(), this.getY() + 0.4, this.getZ(), 10, 0.4, 0.25, 0.4, 0.03);

        this.discard();
        return true;
    }

    @Override
    protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        ItemStack stack = player.getItemInHand(hand);

        if (player.isShiftKeyDown() && (stack.isEmpty() || stack.is(ModItems.APEX_WRENCH))) {
            if (!this.level().isClientSide() && this.level() instanceof ServerLevel sw) {
                this.revertToMob(sw, player, true);
                player.sendOverlayMessage(Component.literal("§bApexDrive §8» §aReverted to §f"
                        + (getStoredMobName().isEmpty() ? "mob" : getStoredMobName())));
            }
            return InteractionResult.SUCCESS;
        }

        int fuelGain = getFuelValue(stack.getItem());
        if (fuelGain > 0) {
            if (!this.level().isClientSide()) {
                if (this.getFuel() >= MAX_FUEL && !stack.is(Items.BLAZE_POWDER) && !stack.is(Items.REDSTONE)) {
                    player.sendOverlayMessage(Component.literal("§eTank is already full! (100%)"));
                    return InteractionResult.SUCCESS;
                }
                this.setFuel(this.getFuel() + fuelGain);
                if (stack.is(Items.BLAZE_POWDER)) {
                    this.entityData.set(NITRO_COOLDOWN, 0);
                } else if (stack.is(Items.REDSTONE)) {
                    this.entityData.set(NITRO_COOLDOWN, Math.max(0, this.getNitroCooldown() - 25));
                }
                if (!player.getAbilities().instabuild) {
                    stack.shrink(1);
                }
                this.level().playSound(null, this.getX(), this.getY(), this.getZ(),
                        ModSounds.REFUEL, SoundSource.NEUTRAL, 0.8f, 1.0f);
                if (this.level() instanceof ServerLevel sw) {
                    sw.sendParticles(ParticleTypes.HAPPY_VILLAGER, this.getX(), this.getY() + 0.8, this.getZ(), 8, 0.4, 0.3, 0.4, 0.05);
                }
                player.sendOverlayMessage(Component.literal("§bApexDrive §8» §aRefueled! Fuel: §f" + getFuelPercent() + "%"));
            }
            return InteractionResult.SUCCESS;
        }

        if (stack.is(Items.IRON_INGOT)) {
            if (!this.level().isClientSide()) {
                if (this.getHealth() >= this.getMaxHealth()) {
                    player.sendOverlayMessage(Component.literal("§eVehicle is already at full health!"));
                    return InteractionResult.SUCCESS;
                }
                this.heal(20.0f);
                if (!player.getAbilities().instabuild) {
                    stack.shrink(1);
                }
                this.level().playSound(null, this.getX(), this.getY(), this.getZ(),
                        ModSounds.WRENCH_CLANK, SoundSource.NEUTRAL, 0.9f, 1.0f);
                player.sendOverlayMessage(Component.literal("§bApexDrive §8» §aRepaired! HP: §f"
                        + Math.round(this.getHealth()) + "/" + Math.round(this.getMaxHealth())));
            }
            return InteractionResult.SUCCESS;
        }

        if (stack.is(ModItems.APEX_WRENCH)) {
            if (!this.level().isClientSide()) {
                boolean repaired = false;
                if (this.getHealth() < this.getMaxHealth()) {
                    this.heal(15.0f);
                    repaired = true;
                    this.level().playSound(null, this.getX(), this.getY(), this.getZ(),
                            ModSounds.WRENCH_CLANK, SoundSource.NEUTRAL, 0.85f, 1.1f);
                }
                String vName = Component.translatable(getVehicleType().translationKey).getString();
                String mobInfo = getStoredMobName().isEmpty() ? "Standalone" : getStoredMobName();
                player.sendOverlayMessage(Component.literal(
                        "§b" + vName + " §7| HP: §f" + Math.round(getHealth()) + "/" + Math.round(getMaxHealth())
                                + " §7| Fuel: §f" + getFuelPercent() + "%"
                                + " §7| Mob: §e" + mobInfo
                                + (repaired ? " §a(+15 HP)" : "")
                ));
            }
            return InteractionResult.SUCCESS;
        }

        if (!this.level().isClientSide() && !this.isVehicle()) {
            player.startRiding(this);
            return InteractionResult.SUCCESS;
        }
        return InteractionResult.SUCCESS;
    }

    private int getFuelValue(Item item) {
        if (item == Items.COAL || item == Items.CHARCOAL) {
            return 250;
        }
        if (item == Items.COAL_BLOCK) {
            return 900;
        }
        if (item == Items.REDSTONE) {
            return 150;
        }
        if (item == Items.BLAZE_POWDER) {
            return 400;
        }
        return 0;
    }

    @Nullable
    @Override
    public LivingEntity getControllingPassenger() {
        return this.getFirstPassenger() instanceof Player player ? player : null;
    }

    @Override
    protected Vec3 getPassengerAttachmentPoint(Entity passenger, EntityDimensions dimensions, float scaleFactor) {
        return new Vec3(0.0, getVehicleType().rideHeight, 0.0);
    }

    @Override
    public void tick() {
        super.tick();
        VehicleType type = getVehicleType();

        if (this.level().isClientSide()) {
            this.prevWheelSpin = this.wheelSpin;
            this.prevPropellerSpin = this.propellerSpin;
            double horizSpeed = this.getDeltaMovement().horizontalDistance();
            this.wheelSpin += (float) (horizSpeed * 2.8);
            this.propellerSpin += (this.isVehicle() ? (getNitroTicks() > 0 ? 1.8f : 1.05f) : 0.12f);

            if (this.isVehicle() && (horizSpeed > 0.06 || getNitroTicks() > 0)) {
                spawnMovementParticles(type, getNitroTicks() > 0);
            }
            return;
        }

        int nitro = getNitroTicks();
        if (nitro > 0) {
            this.entityData.set(NITRO_TICKS, nitro - 1);
        }
        int cd = getNitroCooldown();
        if (cd > 0) {
            this.entityData.set(NITRO_COOLDOWN, cd - 1);
        }
        if (this.weaponCooldown > 0) {
            this.weaponCooldown--;
        }

        if (this.getControllingPassenger() instanceof Player rider) {
            if (isAquaticVariant() && this.isUnderWater()) {
                rider.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 40, 0, true, false, false));
            }
            if (isFireproofVariant() && (this.isInLava() || this.isOnFire())) {
                rider.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 40, 0, true, false, false));
            }

            if (rider.isSprinting() && this.getDeltaMovement().horizontalDistance() > 0.08
                    && getNitroCooldown() <= 0 && getNitroTicks() <= 0) {
                triggerNitro(rider);
            }

            if (type.ramDamage > 0 && this.getDeltaMovement().horizontalDistance() > 0.16 && this.level() instanceof ServerLevel sw) {
                AABB hitBox = this.getBoundingBox().inflate(0.45, 0.2, 0.45);
                List<Monster> targets = this.level().getEntitiesOfClass(Monster.class, hitBox, Entity::isAlive);
                for (Monster mob : targets) {
                    mob.hurtServer(sw, this.damageSources().mobAttack(this), type.ramDamage);
                    Vec3 push = mob.position().subtract(this.position()).normalize().scale(0.95);
                    mob.push(push.x, 0.35, push.z);
                }
            }

            double speed = this.getDeltaMovement().horizontalDistance();
            if (speed > 0.06) {
                if (++engineSoundTimer >= 16) {
                    engineSoundTimer = 0;
                    float pitch = (type == VehicleType.BIPLANE ? 1.45f : type == VehicleType.HOVER ? 1.25f : type == VehicleType.TANK ? 0.65f : 0.95f)
                            + (getNitroTicks() > 0 ? 0.28f : 0.0f);
                    this.level().playSound(null, this.getX(), this.getY(), this.getZ(),
                            ModSounds.ENGINE_HUM, SoundSource.NEUTRAL, 0.22f, pitch);
                }
            }

            if (++hudUpdateTimer >= 5) {
                hudUpdateTimer = 0;
                String vName = Component.translatable(type.translationKey).getString();
                String nitroTxt;
                if (getNitroTicks() > 0) {
                    nitroTxt = "§6ACTIVE!";
                } else if (getNitroCooldown() > 0) {
                    nitroTxt = "§7" + ((getNitroCooldown() + 19) / 20) + "s";
                } else if (getFuel() < NITRO_FUEL_COST) {
                    nitroTxt = "§cNO FUEL";
                } else {
                    nitroTxt = "§aREADY";
                }
                int fuelCost = type.weaponCooldownTicks <= 9 ? 2 : 5;
                String wpnTxt;
                if (this.weaponCooldown > 0) {
                    wpnTxt = String.format("§7%.1fs", this.weaponCooldown / 20.0f);
                } else if (getFuel() < fuelCost) {
                    wpnTxt = "§cNO FUEL";
                } else {
                    wpnTxt = "§aREADY";
                }
                int kmh = (int) Math.round(speed * 72.0);
                String fuelColor = getFuelPercent() <= 15 ? "§c" : getFuelPercent() <= 40 ? "§e" : "§a";
                rider.sendOverlayMessage(Component.literal(
                        "§b" + vName + " §8| §7Fuel: " + fuelColor + getFuelPercent() + "%"
                                + " §8| §7Spd: §f" + kmh
                                + " §8| §7Nitro: " + nitroTxt
                                + " §8| §7Wpn: " + wpnTxt + " §8(R-Click)"
                ));
            }
        } else {
            this.jumpHeld = false;
        }
    }

    private void spawnMovementParticles(VehicleType type, boolean boosting) {
        Vec3 back = Vec3.directionFromRotation(0.0f, this.getYRot()).scale(-0.95);
        double px = this.getX() + back.x;
        double py = this.getY() + 0.35;
        double pz = this.getZ() + back.z;
        Level w = this.level();

        if (boosting) {
            w.addParticle(ParticleTypes.FLAME, px, py, pz, 0, 0.02, 0);
            w.addParticle(ParticleTypes.SOUL_FIRE_FLAME, px, py + 0.1, pz, 0, 0.01, 0);
            return;
        }
        switch (type) {
            case HYDRO -> w.addParticle(ParticleTypes.SPLASH, px, this.getY() + 0.15, pz, 0, 0.05, 0);
            case HOVER -> w.addParticle(ParticleTypes.END_ROD, px, py + 0.1, pz, 0, -0.02, 0);
            case BIPLANE -> w.addParticle(ParticleTypes.CLOUD, px, py + 0.25, pz, 0, 0, 0);
            default -> w.addParticle(ParticleTypes.SMOKE, px, py, pz, 0, 0.02, 0);
        }
    }

    @Override
    public void travel(Vec3 travelVector) {
        if (!this.isAlive()) {
            super.travel(travelVector);
            return;
        }

        if (this.isVehicle() && this.getControllingPassenger() instanceof Player rider) {
            VehicleType type = getVehicleType();
            this.setYRot(rider.getYRot());
            this.yRotO = this.getYRot();
            this.setXRot(rider.getXRot() * 0.45f);
            this.setRot(this.getYRot(), this.getXRot());
            this.yBodyRot = this.getYRot();
            this.yHeadRot = this.yBodyRot;

            float forward = rider.zza;
            float sideways = rider.xxa * 0.5f;
            boolean hasFuel = getFuel() > 0;
            boolean boosting = getNitroTicks() > 0 && hasFuel;

            double targetSpeed;
            if (!hasFuel) {
                targetSpeed = 0.12;
            } else if (boosting) {
                targetSpeed = type.nitroSpeed;
            } else {
                targetSpeed = type.baseSpeed;
            }

            if (type.canFly) {
                travelFlying(type, forward, sideways, targetSpeed, hasFuel);
            } else if (type.canFloatWater && this.isInWater()) {
                travelWater(forward, sideways, boosting ? 0.72 : 0.48, hasFuel);
            } else {
                travelGround(type, forward, sideways, targetSpeed, hasFuel);
            }

            if (!this.level().isClientSide() && hasFuel && (Math.abs(forward) > 0.05f || Math.abs(sideways) > 0.05f || (type.canFly && jumpHeld))) {
                if (++moveFuelCounter >= 20 * type.fuelBurnInterval) {
                    moveFuelCounter = 0;
                    this.setFuel(this.getFuel() - 1);
                }
            }
            return;
        }

        VehicleType type = getVehicleType();
        if (type.canFloatWater && this.isInWater()) {
            Vec3 v = this.getDeltaMovement();
            this.setDeltaMovement(v.x * 0.7, Math.min(0.08, v.y + 0.04), v.z * 0.7);
            this.move(MoverType.SELF, this.getDeltaMovement());
            return;
        }
        if (type.canFloatLava && this.isInLava()) {
            Vec3 v = this.getDeltaMovement();
            this.setDeltaMovement(v.x * 0.7, 0.06, v.z * 0.7);
            this.move(MoverType.SELF, this.getDeltaMovement());
            return;
        }
        Vec3 v = this.getDeltaMovement();
        this.setDeltaMovement(v.x * 0.65, v.y, v.z * 0.65);
        super.travel(Vec3.ZERO);
    }

    private void travelGround(VehicleType type, float forward, float sideways, double speed, boolean hasFuel) {
        if (forward < 0.0f) {
            forward *= 0.55f;
        }
        this.setSpeed((float) speed);
        super.travel(new Vec3(sideways, 0.0, forward));

        if (jumpHeld && this.onGround() && hasFuel) {
            Vec3 v = this.getDeltaMovement();
            this.setDeltaMovement(v.x, type.jumpStrength, v.z);
        }
    }

    private void travelWater(float forward, float sideways, double waterSpeed, boolean hasFuel) {
        this.setNoGravity(false);
        Vec3 input = new Vec3(sideways, 0.0, forward * (forward < 0 ? 0.5f : 1.0f));
        Vec3 vel = this.getDeltaMovement();
        Vec3 moveDir = movementToVelocity(input, waterSpeed, this.getYRot());
        double yVel = this.isUnderWater() ? 0.14 : (jumpHeld && hasFuel ? 0.18 : 0.02);
        this.setDeltaMovement(
                Mth.lerp(0.32, vel.x, moveDir.x),
                Mth.lerp(0.25, vel.y, yVel),
                Mth.lerp(0.32, vel.z, moveDir.z)
        );
        this.move(MoverType.SELF, this.getDeltaMovement());
    }

    private void travelFlying(VehicleType type, float forward, float sideways, double airSpeed, boolean hasFuel) {
        Vec3 vel = this.getDeltaMovement();
        Vec3 moveDir = movementToVelocity(new Vec3(sideways, 0.0, forward), airSpeed, this.getYRot());

        double yVel;
        if (type == VehicleType.HOVER && (this.isInLava() || this.isInWater())) {
            yVel = jumpHeld && hasFuel ? 0.28 : 0.10;
        } else if (jumpHeld && hasFuel) {
            yVel = 0.28;
        } else if (type == VehicleType.HOVER) {
            yVel = isAboveBlock(1.4) ? -0.02 : -0.08;
        } else {
            yVel = Math.abs(forward) > 0.1 ? -0.04 : -0.10;
        }

        if (this.onGround() && !jumpHeld) {
            yVel = -0.05;
        }

        this.setDeltaMovement(
                Mth.lerp(0.26, vel.x, moveDir.x),
                Mth.lerp(0.22, vel.y, yVel),
                Mth.lerp(0.26, vel.z, moveDir.z)
        );
        this.resetFallDistance();
        this.move(MoverType.SELF, this.getDeltaMovement());
    }

    private boolean isAboveBlock(double maxDist) {
        BlockPos.MutableBlockPos m = this.blockPosition().mutable();
        for (int i = 0; i < (int) Math.ceil(maxDist); i++) {
            m.move(0, -1, 0);
            BlockState bs = this.level().getBlockState(m);
            if (!bs.isAir()) {
                return true;
            }
        }
        return false;
    }

    private static Vec3 movementToVelocity(Vec3 input, double speed, float yaw) {
        double len = input.lengthSqr();
        if (len < 1.0E-5) {
            return Vec3.ZERO;
        }
        Vec3 norm = (len > 1.0 ? input.normalize() : input).scale(speed);
        float sin = Mth.sin(yaw * (float) (Math.PI / 180.0));
        float cos = Mth.cos(yaw * (float) (Math.PI / 180.0));
        return new Vec3(norm.x * cos - norm.z * sin, 0.0, norm.z * cos + norm.x * sin);
    }

    @Override
    public boolean causeFallDamage(double fallDistance, float damageMultiplier, DamageSource damageSource) {
        if (getVehicleType().canFly) {
            return false;
        }
        return super.causeFallDamage(Math.max(0.0, fallDistance - 4.0), damageMultiplier * 0.4f, damageSource);
    }

    @Override
    public boolean hurtServer(ServerLevel level, DamageSource source, float amount) {
        if (isFireproofVariant() && (source.is(DamageTypes.LAVA)
                || source.is(DamageTypes.IN_FIRE)
                || source.is(DamageTypes.ON_FIRE)
                || source.is(DamageTypes.HOT_FLOOR))) {
            return false;
        }
        return super.hurtServer(level, source, amount);
    }

    @Override
    protected int decreaseAirSupply(int air) {
        if (isAquaticVariant() || getVehicleType() == VehicleType.HYDRO || getVehicleType() == VehicleType.HOVER) {
            return air;
        }
        return super.decreaseAirSupply(air);
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean requiresCustomPersistence() {
        return true;
    }

    @Override
    public boolean removeWhenFarAway(double distanceToClosestPlayer) {
        return false;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.WRENCH_CLANK;
    }

    @Override
    public void die(DamageSource damageSource) {
        if (!this.level().isClientSide() && this.level() instanceof ServerLevel sw && !reverted) {
            this.revertToMob(sw, null, true);
            return;
        }
        super.die(damageSource);
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putString("VehicleType", getVehicleType().id);
        output.putInt("Fuel", getFuel());
        output.putBoolean("FireproofVariant", isFireproofVariant());
        output.putBoolean("AquaticVariant", isAquaticVariant());
        output.putString("StoredMobId", storedMobId);
        output.putString("StoredMobName", getStoredMobName());
        if (!storedMobNbt.isEmpty()) {
            output.store("StoredMobNbt", CompoundTag.CODEC, storedMobNbt);
        }
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        setVehicleType(VehicleType.byId(input.getStringOr("VehicleType", VehicleType.ROVER.id)));
        setFuel(input.getIntOr("Fuel", MAX_FUEL));
        this.entityData.set(FIREPROOF_VARIANT, input.getBooleanOr("FireproofVariant", false));
        this.entityData.set(AQUATIC_VARIANT, input.getBooleanOr("AquaticVariant", false));
        this.storedMobId = input.getStringOr("StoredMobId", "");
        this.entityData.set(STORED_MOB_NAME, input.getStringOr("StoredMobName", ""));
        this.storedMobNbt = input.read("StoredMobNbt", CompoundTag.CODEC).orElseGet(CompoundTag::new);
    }
}
