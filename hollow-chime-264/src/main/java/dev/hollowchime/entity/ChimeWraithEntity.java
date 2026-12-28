package dev.hollowchime.entity;

import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;
import net.minecraft.ChatFormatting;

import java.util.UUID;

public class ChimeWraithEntity extends PathfinderMob {
    private static final EntityDataAccessor<Boolean> STALKER_MODE =
            SynchedEntityData.defineId(ChimeWraithEntity.class, EntityDataSerializers.BOOLEAN);
    private static final EntityDataAccessor<Float> STARE_TICKS =
            SynchedEntityData.defineId(ChimeWraithEntity.class, EntityDataSerializers.FLOAT);

    private UUID targetPlayerUuid;
    private int lifeTicks = 0;
    private int maxLifeTicks = 20 * 28;
    private int ambientChimeCooldown = 60;
    private int stareCounter = 0;
    private int strikeCooldown = 0;
    private boolean dissolving = false;

    public ChimeWraithEntity(EntityType<? extends PathfinderMob> entityType, Level level) {
        super(entityType, level);
        this.setPersistenceRequired();
        this.xpReward = 10;
    }

    public static AttributeSupplier.Builder createAttributes() {
        return PathfinderMob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 28.0)
                .add(Attributes.MOVEMENT_SPEED, 0.27)
                .add(Attributes.ATTACK_DAMAGE, 5.0)
                .add(Attributes.FOLLOW_RANGE, 36.0)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.65);
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        super.defineSynchedData(builder);
        builder.define(STALKER_MODE, false);
        builder.define(STARE_TICKS, 0.0f);
    }

    public boolean isStalkerMode() {
        return this.entityData.get(STALKER_MODE);
    }

    public void setStalkerMode(boolean stalker) {
        this.entityData.set(STALKER_MODE, stalker);
        this.maxLifeTicks = stalker ? 20 * 32 : 20 * 22;
    }

    public void setTargetPlayer(UUID uuid) {
        this.targetPlayerUuid = uuid;
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide()) {
            if (this.random.nextInt(4) == 0) {
                this.level().addParticle(
                        this.isStalkerMode() ? ParticleTypes.SOUL_FIRE_FLAME : ParticleTypes.ASH,
                        this.getX() + (this.random.nextDouble() - 0.5) * 0.7,
                        this.getY() + 0.4 + this.random.nextDouble() * 1.6,
                        this.getZ() + (this.random.nextDouble() - 0.5) * 0.7,
                        0.0, 0.015, 0.0
                );
            }
            return;
        }

        if (!(this.level() instanceof ServerLevel serverLevel) || this.dissolving) {
            return;
        }

        lifeTicks++;
        if (strikeCooldown > 0) strikeCooldown--;
        if (lifeTicks >= maxLifeTicks) {
            vanishQuietly(serverLevel);
            return;
        }

        if (--ambientChimeCooldown <= 0) {
            ambientChimeCooldown = this.isStalkerMode() ? 75 : 110;
            serverLevel.playSound(null, this.getX(), this.getY() + 1.4, this.getZ(),
                    this.isStalkerMode() ? ModSounds.HOLLOW_TOLL : ModSounds.ECHO_WHISPER,
                    SoundSource.HOSTILE, this.isStalkerMode() ? 0.65f : 0.45f,
                    this.isStalkerMode() ? 0.8f : 1.05f);
        }

        Player target = resolveTarget(serverLevel);
        if (target == null || !target.isAlive() || target.isSpectator()) {
            return;
        }

        double distSq = this.distanceToSqr(target);
        boolean lookedAt = isPlayerLookingAtMe(target, 0.84);
        this.getLookControl().setLookAt(target, 18.0f, 18.0f);

        if (!this.isStalkerMode()) {
            if (lookedAt) {
                stareCounter++;
                this.entityData.set(STARE_TICKS, (float) stareCounter);
                if (stareCounter >= 24) {
                    vanishQuietly(serverLevel);
                    return;
                }
            } else if (stareCounter > 0) {
                stareCounter--;
                this.entityData.set(STARE_TICKS, (float) stareCounter);
            }

            if (distSq < 49.0) {
                vanishQuietly(serverLevel);
            }
        } else {
            boolean playerQuiet = target.isShiftKeyDown() && target.getDeltaMovement().horizontalDistanceSqr() < 0.0025;
            double moveSpeed = playerQuiet ? 0.22 : (lookedAt ? 0.88 : 1.18);

            if (playerQuiet && distSq > 25.0) {
                this.getNavigation().stop();
                Vec3 sway = new Vec3(Math.sin(this.tickCount * 0.08) * 0.015, 0.0, Math.cos(this.tickCount * 0.08) * 0.015);
                this.push(sway.x, sway.y, sway.z);
            } else {
                this.getNavigation().moveTo(target, moveSpeed);
            }

            if (distSq < 4.4 && strikeCooldown <= 0 && !target.getAbilities().instabuild) {
                strikeCooldown = 60;
                target.hurtServer(serverLevel, this.damageSources().mobAttack(this), 6.0f);
                target.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 90, 0, false, false, false));
                target.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 50, 0, false, false, false));
                serverLevel.playSound(null, target.getX(), target.getY() + 1.0, target.getZ(),
                        ModSounds.HOLLOW_TOLL, SoundSource.HOSTILE, 1.0f, 0.68f);
                if (target instanceof ServerPlayer sp) {
                    ResonanceManager.setResonance(sp, 36.0f);
                    sp.sendOverlayMessage(Component.literal("Silence returns... for now.")
                            .withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
                }
                vanishQuietly(serverLevel);
            }
        }
    }

    private Player resolveTarget(ServerLevel serverLevel) {
        if (this.targetPlayerUuid != null) {
            Entity e = serverLevel.getEntity(this.targetPlayerUuid);
            if (e instanceof Player p) {
                return p;
            }
        }
        return serverLevel.getNearestPlayer(this, 36.0);
    }

    private boolean isPlayerLookingAtMe(Player player, double dotThreshold) {
        Vec3 look = player.getViewVector(1.0f).normalize();
        Vec3 toSelf = new Vec3(
                this.getX() - player.getX(),
                (this.getY() + 1.45) - player.getEyeY(),
                this.getZ() - player.getZ()
        ).normalize();
        return look.dot(toSelf) > dotThreshold;
    }

    public void banishWithChime() {
        if (this.dissolving || !(this.level() instanceof ServerLevel serverLevel)) {
            return;
        }
        this.dissolving = true;
        serverLevel.playSound(null, this.getX(), this.getY() + 1.2, this.getZ(),
                ModSounds.WRAITH_VANISH, SoundSource.HOSTILE, 1.0f, 1.15f);
        serverLevel.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, this.getX(), this.getY() + 1.2, this.getZ(), 32, 0.55, 0.85, 0.55, 0.06);
        serverLevel.sendParticles(ParticleTypes.LARGE_SMOKE, this.getX(), this.getY() + 1.1, this.getZ(), 18, 0.45, 0.75, 0.45, 0.03);
        if (this.random.nextFloat() < 0.65f) {
            this.spawnAtLocation(serverLevel, new ItemStack(Items.AMETHYST_SHARD, 1));
        }
        this.discard();
    }

    public void vanishQuietly(ServerLevel serverLevel) {
        if (this.dissolving) return;
        this.dissolving = true;
        serverLevel.playSound(null, this.getX(), this.getY() + 1.1, this.getZ(),
                ModSounds.WRAITH_VANISH, SoundSource.HOSTILE, 0.65f, 0.85f);
        serverLevel.sendParticles(ParticleTypes.ASH, this.getX(), this.getY() + 1.2, this.getZ(), 24, 0.45, 0.75, 0.45, 0.03);
        this.discard();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.CRACKED_BELL_RING;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.WRAITH_VANISH;
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        super.addAdditionalSaveData(output);
        output.putBoolean("StalkerMode", isStalkerMode());
        output.putInt("LifeTicks", lifeTicks);
        if (targetPlayerUuid != null) {
            output.putString("TargetUuid", targetPlayerUuid.toString());
        }
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        super.readAdditionalSaveData(input);
        setStalkerMode(input.getBooleanOr("StalkerMode", false));
        this.lifeTicks = input.getIntOr("LifeTicks", 0);
        String raw = input.getStringOr("TargetUuid", "");
        if (!raw.isEmpty()) {
            try {
                this.targetPlayerUuid = UUID.fromString(raw);
            } catch (IllegalArgumentException ignored) {}
        }
    }
}
