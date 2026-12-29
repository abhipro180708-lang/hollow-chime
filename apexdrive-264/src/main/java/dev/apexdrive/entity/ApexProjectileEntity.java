package dev.apexdrive.entity;

import dev.apexdrive.registry.ModSounds;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.UUID;

public class ApexProjectileEntity extends Entity {
    public enum Style {
        ROCKET,        // 0: amber missile, AoE blast
        CANNON,        // 1: heavy siege shell, big AoE boom
        PLASMA_HOMING, // 2: violet/cyan smart-homing plasma missile
        TORPEDO,       // 3: cyan hydro depth-torpedo
        BONE,          // 4: fast piercing white bone bolt
        VENOM,         // 5: green venom web-missile (poison + slow)
        MORTAR,        // 6: arching cluster TNT mortar (safe AoE)
        LASER,         // 7: sleek cyan pulse blaster bolt
        FIREBALL       // 8: orange turbo exhaust fire-charge
    }

    private static final EntityDataAccessor<Integer> STYLE =
            SynchedEntityData.defineId(ApexProjectileEntity.class, EntityDataSerializers.INT);

    private UUID ownerUuid;
    private float damage = 8.0f;
    private float blastRadius = 2.6f;
    private int lifeTicks = 0;
    private int maxLife = 80;
    private boolean homing = false;
    private boolean gravityArc = false;
    private boolean cluster = false;
    private boolean exploded = false;

    public ApexProjectileEntity(EntityType<? extends ApexProjectileEntity> entityType, Level level) {
        super(entityType, level);
        this.noPhysics = false;
    }

    @Override
    protected void defineSynchedData(SynchedEntityData.Builder builder) {
        builder.define(STYLE, Style.ROCKET.ordinal());
    }

    public Style getStyle() {
        int idx = this.entityData.get(STYLE);
        Style[] vals = Style.values();
        return idx >= 0 && idx < vals.length ? vals[idx] : Style.ROCKET;
    }

    public void configure(Style style, Player shooter, Vec3 velocity, float damage, float blastRadius,
                          int maxLife, boolean homing, boolean gravityArc, boolean cluster) {
        this.entityData.set(STYLE, style.ordinal());
        this.ownerUuid = shooter != null ? shooter.getUUID() : null;
        this.setDeltaMovement(velocity);
        this.damage = damage;
        this.blastRadius = blastRadius;
        this.maxLife = maxLife;
        this.homing = homing;
        this.gravityArc = gravityArc;
        this.cluster = cluster;
        orientToVelocity(velocity);
    }

    private void orientToVelocity(Vec3 v) {
        if (v.lengthSqr() > 1.0E-5) {
            double h = Math.sqrt(v.x * v.x + v.z * v.z);
            this.setYRot((float) (Math.atan2(v.x, v.z) * (180.0 / Math.PI)));
            this.setXRot((float) (Math.atan2(v.y, h) * (180.0 / Math.PI)));
        }
    }

    @Override
    public void tick() {
        super.tick();
        lifeTicks++;

        // Client trail particles
        if (this.level().isClientSide()) {
            Style st = getStyle();
            var particle = switch (st) {
                case PLASMA_HOMING -> ParticleTypes.SOUL_FIRE_FLAME;
                case TORPEDO -> ParticleTypes.SPLASH;
                case VENOM -> ParticleTypes.HAPPY_VILLAGER;
                case LASER -> ParticleTypes.ELECTRIC_SPARK;
                case BONE -> ParticleTypes.CLOUD;
                case CANNON, MORTAR -> ParticleTypes.LARGE_SMOKE;
                default -> ParticleTypes.FLAME;
            };
            this.level().addParticle(particle, this.getX(), this.getY(), this.getZ(), 0, 0, 0);
            if (st == Style.ROCKET || st == Style.PLASMA_HOMING) {
                this.level().addParticle(ParticleTypes.SMOKE, this.getX(), this.getY(), this.getZ(), 0, 0.01, 0);
            }
            return;
        }

        if (!(this.level() instanceof ServerLevel sw) || exploded) {
            return;
        }
        if (lifeTicks >= maxLife) {
            detonate(sw);
            return;
        }

        Vec3 vel = this.getDeltaMovement();
        // Smart homing toward nearest hostile mob within 28 blocks
        if (homing) {
            AABB search = this.getBoundingBox().inflate(28.0);
            List<Monster> foes = sw.getEntitiesOfClass(Monster.class, search, Entity::isAlive);
            Monster best = null;
            double bestD = Double.MAX_VALUE;
            for (Monster m : foes) {
                double d = m.distanceToSqr(this);
                if (d < bestD) {
                    bestD = d;
                    best = m;
                }
            }
            if (best != null) {
                double speed = Math.max(0.75, vel.length());
                Vec3 want = best.position().add(0, best.getBbHeight() * 0.5, 0).subtract(this.position()).normalize().scale(speed);
                vel = vel.lerp(want, 0.24);
                this.setDeltaMovement(vel);
            }
        }
        if (gravityArc) {
            vel = vel.add(0, -0.045, 0);
            this.setDeltaMovement(vel);
        }

        orientToVelocity(vel);
        this.move(MoverType.SELF, vel);

        // Check entity hit
        AABB hitBox = this.getBoundingBox().inflate(0.55);
        List<LivingEntity> hits = sw.getEntitiesOfClass(LivingEntity.class, hitBox, e ->
                e.isAlive()
                        && !(e instanceof ApexVehicleEntity)
                        && (ownerUuid == null || !e.getUUID().equals(ownerUuid)));
        if (!hits.isEmpty() || this.horizontalCollision || this.verticalCollision) {
            detonate(sw);
        }
    }

    private void detonate(ServerLevel sw) {
        if (exploded) return;
        exploded = true;

        Style st = getStyle();
        if (blastRadius > 0.5f) {
            AABB area = this.getBoundingBox().inflate(blastRadius);
            List<LivingEntity> victims = sw.getEntitiesOfClass(LivingEntity.class, area, e ->
                    e.isAlive()
                            && !(e instanceof ApexVehicleEntity)
                            && (ownerUuid == null || !e.getUUID().equals(ownerUuid)));
            for (LivingEntity v : victims) {
                v.hurtServer(sw, this.damageSources().explosion(this, null), damage);
                Vec3 push = v.position().subtract(this.position());
                if (push.lengthSqr() > 1.0E-4) {
                    push = push.normalize().scale(st == Style.CANNON ? 1.15 : 0.65);
                    v.push(push.x, 0.32, push.z);
                }
                if (st == Style.VENOM) {
                    v.addEffect(new MobEffectInstance(MobEffects.POISON, 80, 0));
                    v.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 90, 1));
                } else if (st == Style.FIREBALL) {
                    v.igniteForSeconds(4.0f);
                }
            }
        }

        // Visual FX (ZERO block destruction so player bases are safe!)
        switch (st) {
            case CANNON, MORTAR -> {
                sw.sendParticles(ParticleTypes.EXPLOSION_EMITTER, this.getX(), this.getY(), this.getZ(), 1, 0, 0, 0, 0);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.CANNON_BOOM, SoundSource.NEUTRAL, 1.0f, 0.9f);
            }
            case PLASMA_HOMING -> {
                sw.sendParticles(ParticleTypes.SOUL_FIRE_FLAME, this.getX(), this.getY(), this.getZ(), 26, 0.6, 0.6, 0.6, 0.12);
                sw.sendParticles(ParticleTypes.ELECTRIC_SPARK, this.getX(), this.getY(), this.getZ(), 18, 0.5, 0.5, 0.5, 0.15);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.PLASMA_FIRE, SoundSource.NEUTRAL, 0.9f, 0.8f);
            }
            case TORPEDO -> {
                sw.sendParticles(ParticleTypes.EXPLOSION, this.getX(), this.getY(), this.getZ(), 2, 0.4, 0.4, 0.4, 0.05);
                sw.sendParticles(ParticleTypes.SPLASH, this.getX(), this.getY(), this.getZ(), 32, 0.9, 0.5, 0.9, 0.12);
                sw.playSound(null, this.getX(), this.getY(), this.getZ(), ModSounds.CANNON_BOOM, SoundSource.NEUTRAL, 0.85f, 1.25f);
            }
            case VENOM -> {
                sw.sendParticles(ParticleTypes.HAPPY_VILLAGER, this.getX(), this.getY(), this.getZ(), 20, 0.6, 0.5, 0.6, 0.08);
                sw.sendParticles(ParticleTypes.SMOKE, this.getX(), this.getY(), this.getZ(), 10, 0.4, 0.4, 0.4, 0.04);
            }
            case BONE, LASER -> sw.sendParticles(ParticleTypes.ELECTRIC_SPARK, this.getX(), this.getY(), this.getZ(), 10, 0.25, 0.25, 0.25, 0.08);
            default -> {
                sw.sendParticles(ParticleTypes.EXPLOSION, this.getX(), this.getY(), this.getZ(), 1, 0.2, 0.2, 0.2, 0);
                sw.sendParticles(ParticleTypes.FLAME, this.getX(), this.getY(), this.getZ(), 14, 0.4, 0.4, 0.4, 0.08);
            }
        }

        // Cluster mortar bursts into 3 secondary safe blasts!
        if (cluster) {
            for (int i = 0; i < 3; i++) {
                double ang = (Math.PI * 2.0 * i) / 3.0;
                double ox = Math.cos(ang) * 2.1;
                double oz = Math.sin(ang) * 2.1;
                sw.sendParticles(ParticleTypes.EXPLOSION, this.getX() + ox, this.getY() + 0.3, this.getZ() + oz, 1, 0.2, 0.2, 0.2, 0);
                AABB sub = new AABB(this.getX() + ox - 2.0, this.getY() - 1.5, this.getZ() + oz - 2.0,
                        this.getX() + ox + 2.0, this.getY() + 2.5, this.getZ() + oz + 2.0);
                for (LivingEntity v : sw.getEntitiesOfClass(LivingEntity.class, sub, e ->
                        e.isAlive() && !(e instanceof ApexVehicleEntity) && (ownerUuid == null || !e.getUUID().equals(ownerUuid)))) {
                    v.hurtServer(sw, this.damageSources().explosion(this, null), damage * 0.55f);
                }
            }
        }

        this.discard();
    }

    @Override
    protected void readAdditionalSaveData(ValueInput input) {
        this.entityData.set(STYLE, input.getIntOr("Style", 0));
        this.lifeTicks = input.getIntOr("LifeTicks", 0);
    }

    @Override
    protected void addAdditionalSaveData(ValueOutput output) {
        output.putInt("Style", this.entityData.get(STYLE));
        output.putInt("LifeTicks", lifeTicks);
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean hurtServer(ServerLevel level, net.minecraft.world.damagesource.DamageSource source, float amount) {
        return false;
    }
}
