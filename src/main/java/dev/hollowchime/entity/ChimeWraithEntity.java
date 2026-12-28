package dev.hollowchime.entity;

import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.damage.DamageSource;
import net.minecraft.entity.data.DataTracker;
import net.minecraft.entity.data.TrackedData;
import net.minecraft.entity.data.TrackedDataHandlerRegistry;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.entity.mob.PathAwareEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

import java.util.UUID;

/**
 * Original Gothic Bell-Keeper Spectre ("Bell Wraith").
 *
 * Operates in two distinct modes:
 * 1. Watcher Mode (Stage 2): Stands motionless at the edge of the player's vision.
 *    If the player stares directly at it or walks close, it dissolves into ash & soul smoke.
 * 2. Stalker Mode (Stage 3): Hunts the player's NOISE. Moving fast or swinging draws it in,
 *    while crouching silently makes it hesitate and drift blindly past.
 */
public class ChimeWraithEntity extends PathAwareEntity {
    private static final TrackedData<Boolean> STALKER_MODE =
            DataTracker.registerData(ChimeWraithEntity.class, TrackedDataHandlerRegistry.BOOLEAN);
    private static final TrackedData<Float> STARE_TICKS =
            DataTracker.registerData(ChimeWraithEntity.class, TrackedDataHandlerRegistry.FLOAT);

    private UUID targetPlayerUuid;
    private int lifeTicks = 0;
    private int maxLifeTicks = 20 * 28; // 28 seconds default
    private int ambientChimeCooldown = 60;
    private int stareCounter = 0;
    private int strikeCooldown = 0;
    private boolean dissolving = false;

    public ChimeWraithEntity(EntityType<? extends PathAwareEntity> entityType, World world) {
        super(entityType, world);
        this.setPersistent();
        this.experiencePoints = 10;
    }

    public static DefaultAttributeContainer.Builder createAttributes() {
        return PathAwareEntity.createMobAttributes()
                .add(EntityAttributes.GENERIC_MAX_HEALTH, 28.0)
                .add(EntityAttributes.GENERIC_MOVEMENT_SPEED, 0.27)
                .add(EntityAttributes.GENERIC_ATTACK_DAMAGE, 5.0)
                .add(EntityAttributes.GENERIC_FOLLOW_RANGE, 36.0)
                .add(EntityAttributes.GENERIC_KNOCKBACK_RESISTANCE, 0.65);
    }

    @Override
    protected void initDataTracker(DataTracker.Builder builder) {
        super.initDataTracker(builder);
        builder.add(STALKER_MODE, false);
        builder.add(STARE_TICKS, 0.0f);
    }

    public boolean isStalkerMode() {
        return this.dataTracker.get(STALKER_MODE);
    }

    public void setStalkerMode(boolean stalker) {
        this.dataTracker.set(STALKER_MODE, stalker);
        this.maxLifeTicks = stalker ? 20 * 32 : 20 * 22;
    }

    public void setTargetPlayer(UUID uuid) {
        this.targetPlayerUuid = uuid;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.getWorld().isClient) {
            // Subtle drifting ash mote trail on client
            if (this.random.nextInt(4) == 0) {
                this.getWorld().addParticle(
                        this.isStalkerMode() ? ParticleTypes.SOUL_FIRE_FLAME : ParticleTypes.ASH,
                        this.getX() + (this.random.nextDouble() - 0.5) * 0.9,
                        this.getY() + 0.5 + this.random.nextDouble() * 1.5,
                        this.getZ() + (this.random.nextDouble() - 0.5) * 0.9,
                        0.0,
                        0.015,
                        0.0
                );
            }
            return;
        }

        if (this.dissolving) {
            return;
        }

        ServerWorld serverWorld = (ServerWorld) this.getWorld();
        lifeTicks++;
        if (strikeCooldown > 0) strikeCooldown--;

        PlayerEntity target = resolveTarget(serverWorld);
        if (target == null || !target.isAlive() || target.isSpectator() || lifeTicks > maxLifeTicks) {
            vanishQuietly(serverWorld);
            return;
        }

        // Always slowly turn belfry cage toward the target
        this.getLookControl().lookAt(target, 22.0f, 22.0f);

        double distSq = this.squaredDistanceTo(target);
        boolean lookedAt = isPlayerLookingAtMe(target, 0.90);

        if (--ambientChimeCooldown <= 0) {
            ambientChimeCooldown = this.isStalkerMode() ? 75 + this.random.nextInt(45) : 130 + this.random.nextInt(70);
            serverWorld.playSound(
                    null,
                    this.getX(),
                    this.getY() + 1.4,
                    this.getZ(),
                    ModSounds.ECHO_WHISPER,
                    SoundCategory.HOSTILE,
                    this.isStalkerMode() ? 0.65f : 0.35f,
                    this.isStalkerMode() ? 0.72f : 0.88f
            );
        }

        if (!this.isStalkerMode()) {
            // WATCHER MODE: Stands eerily still at edge of sight; vanishes when stared at or approached
            this.getNavigation().stop();
            this.setVelocity(this.getVelocity().multiply(0.5, 0.8, 0.5));
            if (lookedAt) {
                stareCounter++;
                this.dataTracker.set(STARE_TICKS, (float) stareCounter);
                if (stareCounter >= 8) {
                    if (target instanceof ServerPlayerEntity sp) {
                        sp.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 36, 0, false, false, false));
                    }
                    vanishQuietly(serverWorld);
                }
            } else {
                stareCounter = Math.max(0, stareCounter - 1);
                this.dataTracker.set(STARE_TICKS, (float) stareCounter);
            }

            if (distSq < 49.0) { // within 7 blocks
                vanishQuietly(serverWorld);
            }
        } else {
            // STALKER MODE: Acoustic hunting!
            // If the player crouches silently, the Wraith struggles to pinpoint them.
            boolean playerQuiet = target.isSneaking() && target.getVelocity().horizontalLengthSquared() < 0.0025;
            double moveSpeed = playerQuiet ? 0.22 : (lookedAt ? 0.88 : 1.18);

            if (playerQuiet && distSq > 25.0) {
                // Confused drifting pause while player holds their breath
                this.getNavigation().stop();
                Vec3d sway = new Vec3d(
                        Math.sin(this.age * 0.08) * 0.015,
                        0.0,
                        Math.cos(this.age * 0.08) * 0.015
                );
                this.addVelocity(sway);
            } else {
                this.getNavigation().startMovingTo(target, moveSpeed);
            }

            // Close-range fright strike (scary & survivable, NOT unfair instant-kill)
            if (distSq < 4.4 && strikeCooldown <= 0 && !target.isCreative()) {
                strikeCooldown = 60;
                DamageSource src = this.getDamageSources().mobAttack(this);
                target.damage(src, 6.0f);
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 90, 0, false, false, false));
                target.addStatusEffect(new StatusEffectInstance(StatusEffects.SLOWNESS, 50, 0, false, false, false));
                serverWorld.playSound(
                        null,
                        target.getX(),
                        target.getY() + 1.0,
                        target.getZ(),
                        ModSounds.HOLLOW_TOLL,
                        SoundCategory.HOSTILE,
                        1.0f,
                        0.68f
                );
                if (target instanceof ServerPlayerEntity sp) {
                    ResonanceManager.setResonance(sp, 36.0f);
                    sp.sendMessage(
                            net.minecraft.text.Text.literal("Silence returns... for now.")
                                    .formatted(net.minecraft.util.Formatting.GRAY, net.minecraft.util.Formatting.ITALIC),
                            true
                    );
                }
                vanishQuietly(serverWorld);
            }
        }
    }

    private PlayerEntity resolveTarget(ServerWorld serverWorld) {
        if (this.targetPlayerUuid != null) {
            Entity e = serverWorld.getEntity(this.targetPlayerUuid);
            if (e instanceof PlayerEntity p) {
                return p;
            }
        }
        return serverWorld.getClosestPlayer(this, 36.0);
    }

    private boolean isPlayerLookingAtMe(PlayerEntity player, double dotThreshold) {
        Vec3d look = player.getRotationVec(1.0f).normalize();
        Vec3d toSelf = new Vec3d(
                this.getX() - player.getX(),
                (this.getY() + 1.45) - player.getEyeY(),
                this.getZ() - player.getZ()
        ).normalize();
        return look.dotProduct(toSelf) > dotThreshold;
    }

    public void banishWithChime() {
        if (this.dissolving || !(this.getWorld() instanceof ServerWorld serverWorld)) {
            return;
        }
        this.dissolving = true;
        serverWorld.playSound(
                null,
                this.getX(),
                this.getY() + 1.2,
                this.getZ(),
                ModSounds.WRAITH_VANISH,
                SoundCategory.HOSTILE,
                1.0f,
                1.15f
        );
        serverWorld.spawnParticles(ParticleTypes.SOUL_FIRE_FLAME, this.getX(), this.getY() + 1.2, this.getZ(), 32, 0.55, 0.85, 0.55, 0.06);
        serverWorld.spawnParticles(ParticleTypes.LARGE_SMOKE, this.getX(), this.getY() + 1.1, this.getZ(), 18, 0.45, 0.75, 0.45, 0.03);
        // Small rewarding drop when banished by the player's Tuning Chime
        if (this.random.nextFloat() < 0.65f) {
            this.dropStack(new ItemStack(Items.AMETHYST_SHARD, 1));
        }
        this.discard();
    }

    public void vanishQuietly(ServerWorld serverWorld) {
        if (this.dissolving) {
            return;
        }
        this.dissolving = true;
        serverWorld.playSound(
                null,
                this.getX(),
                this.getY() + 1.2,
                this.getZ(),
                ModSounds.WRAITH_VANISH,
                SoundCategory.HOSTILE,
                0.75f,
                0.85f
        );
        serverWorld.spawnParticles(ParticleTypes.ASH, this.getX(), this.getY() + 1.15, this.getZ(), 36, 0.5, 0.85, 0.5, 0.04);
        serverWorld.spawnParticles(ParticleTypes.SMOKE, this.getX(), this.getY() + 1.0, this.getZ(), 16, 0.4, 0.7, 0.4, 0.02);
        this.discard();
    }

    @Override
    protected void dropLoot(DamageSource damageSource, boolean causedByPlayer) {
        if (causedByPlayer && this.getWorld() instanceof ServerWorld) {
            this.dropStack(new ItemStack(Items.COPPER_INGOT, 1 + this.random.nextInt(2)));
            if (this.random.nextFloat() < 0.6f) {
                this.dropStack(new ItemStack(Items.AMETHYST_SHARD, 1));
            }
        }
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.WRAITH_VANISH;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.WRAITH_VANISH;
    }

    @Override
    public boolean canImmediatelyDespawn(double distanceSquared) {
        return false;
    }

    @Override
    public void writeCustomDataToNbt(NbtCompound nbt) {
        super.writeCustomDataToNbt(nbt);
        nbt.putBoolean("StalkerMode", this.isStalkerMode());
        nbt.putInt("LifeTicks", this.lifeTicks);
        if (this.targetPlayerUuid != null) {
            nbt.putUuid("TargetPlayer", this.targetPlayerUuid);
        }
    }

    @Override
    public void readCustomDataFromNbt(NbtCompound nbt) {
        super.readCustomDataFromNbt(nbt);
        if (nbt.contains("StalkerMode")) {
            this.setStalkerMode(nbt.getBoolean("StalkerMode"));
        }
        if (nbt.contains("LifeTicks")) {
            this.lifeTicks = nbt.getInt("LifeTicks");
        }
        if (nbt.containsUuid("TargetPlayer")) {
            this.targetPlayerUuid = nbt.getUuid("TargetPlayer");
        }
    }
}
