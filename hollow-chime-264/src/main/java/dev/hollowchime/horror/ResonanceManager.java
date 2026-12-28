package dev.hollowchime.horror;

import dev.hollowchime.entity.ChimeWraithEntity;
import dev.hollowchime.registry.ModContent;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.UUID;

public final class ResonanceManager {
    private static final Map<UUID, PlayerAcousticData> PLAYER_DATA = new HashMap<>();
    private static final Random RNG = new Random();

    private static final String[] STAGE1_WHISPERS = {
            "That footstep wasn't yours.",
            "The stone remembered that strike.",
            "Stop. Listen behind you.",
            "Did the tunnel just answer?"
    };

    private static final String[] STAGE2_WHISPERS = {
            "It learns the rhythm of your steps.",
            "Something hung a bell in the dark.",
            "Don't look too fast—it blinks away.",
            "Hold still and let the silence pass."
    };

    private static final String[] STAGE3_WHISPERS = {
            "THE BELL HAS FOUND YOU.",
            "CROUCH. STOP MAKING SOUND.",
            "RING THE CHIME TO BREAK IT."
    };

    private static final class EchoEvent {
        final long triggerTick;
        final SoundEvent sound;
        final float volume;
        final float pitch;

        EchoEvent(long triggerTick, SoundEvent sound, float volume, float pitch) {
            this.triggerTick = triggerTick;
            this.sound = sound;
            this.volume = volume;
            this.pitch = pitch;
        }
    }

    private static final class PlayerAcousticData {
        float resonance = 0.0f;
        int lastStage = 0;
        long nextAmbientTick = 0;
        long nextHeartbeatTick = 0;
        long nextWraithTick = 0;
        long nextTorchTick = 0;
        long nextStepSampleTick = 0;
        final Deque<EchoEvent> echoes = new ArrayDeque<>();
    }

    private ResonanceManager() {}

    private static PlayerAcousticData data(ServerPlayer player) {
        return PLAYER_DATA.computeIfAbsent(player.getUUID(), id -> new PlayerAcousticData());
    }

    public static float getResonance(ServerPlayer player) {
        return data(player).resonance;
    }

    public static int getStage(float resonance) {
        if (resonance < 25f) return 0;
        if (resonance < 50f) return 1;
        if (resonance < 75f) return 2;
        return 3;
    }

    public static void setResonance(ServerPlayer player, float value) {
        PlayerAcousticData d = data(player);
        d.resonance = clamp(value);
        d.lastStage = getStage(d.resonance);
    }

    public static void addResonance(ServerPlayer player, float delta) {
        PlayerAcousticData d = data(player);
        if (delta > 0 && hasHushCharm(player)) {
            delta *= 0.40f;
        }
        d.resonance = clamp(d.resonance + delta);
    }

    public static void resetPlayer(ServerPlayer player) {
        PlayerAcousticData d = data(player);
        d.resonance = 0.0f;
        d.lastStage = 0;
        d.echoes.clear();
        ServerLevel level = player.level();
        List<ChimeWraithEntity> wraiths = level.getEntitiesOfClass(
                ChimeWraithEntity.class,
                player.getBoundingBox().inflate(48.0),
                e -> true
        );
        for (ChimeWraithEntity w : wraiths) {
            w.vanishQuietly(level);
        }
    }

    public static boolean hasHushCharm(ServerPlayer player) {
        if (player.getOffhandItem().is(ModContent.HUSH_CHARM)) return true;
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            ItemStack s = player.getInventory().getItem(i);
            if (s.is(ModContent.HUSH_CHARM)) return true;
        }
        return false;
    }

    public static void onBlockBroken(ServerPlayer player, BlockPos pos) {
        if (player.isSpectator()) return;
        ServerLevel level = player.level();
        int light = level.getMaxLocalRawBrightness(pos);
        float gain = (pos.getY() < 40 || light <= 5) ? 2.4f : 1.0f;
        addResonance(player, gain);

        PlayerAcousticData d = data(player);
        if (d.resonance >= 22f && d.echoes.size() < 6 && RNG.nextFloat() < 0.55f) {
            long delay = 60L + RNG.nextInt(60);
            d.echoes.addLast(new EchoEvent(
                    level.getGameTime() + delay,
                    ModSounds.CRACKED_BELL_RING,
                    0.55f,
                    0.55f + RNG.nextFloat() * 0.16f
            ));
        }
    }

    public static void onCrackedBellRung(ServerPlayer player, BlockPos pos) {
        ServerLevel level = player.level();
        addResonance(player, 36.0f);
        PlayerAcousticData d = data(player);
        int stage = getStage(d.resonance);
        player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 45, 0, false, false, false));

        if (stage >= 2) {
            spawnWraithNear(player, stage >= 3);
            d.nextWraithTick = level.getGameTime() + 20L * 25L;
        } else {
            player.sendOverlayMessage(
                    Component.literal("Something far below heard the bronze crack.")
                            .withStyle(ChatFormatting.DARK_AQUA, ChatFormatting.ITALIC)
            );
        }
    }

    public static void tickServer(MinecraftServer server) {
        long globalTime = server.overworld().getGameTime();
        if (globalTime % 10 != 0) return;

        for (ServerPlayer player : server.getPlayerList().getPlayers()) {
            if (!player.isAlive() || player.isSpectator()) continue;
            tickPlayer(player, globalTime);
        }
    }

    private static void tickPlayer(ServerPlayer player, long now) {
        ServerLevel level = player.level();
        PlayerAcousticData d = data(player);

        BlockPos pos = player.blockPosition();
        long timeOfDay = level.getGameTime() % 24000L;
        boolean isNight = timeOfDay >= 13000L && timeOfDay < 23000L && level.dimensionType().hasSkyLight();
        boolean deepCave = pos.getY() < 42;
        int blockLight = level.getMaxLocalRawBrightness(pos);
        boolean darkArea = blockLight <= 5;
        boolean hasCharm = hasHushCharm(player);
        boolean crouchingStill = player.isShiftKeyDown() && player.getDeltaMovement().horizontalDistanceSqr() < 0.0025;

        float delta = 0.0f;
        if (player.isSprinting()) {
            delta += (isNight || deepCave || darkArea) ? 0.95f : 0.35f;
        } else if (player.getDeltaMovement().horizontalDistanceSqr() > 0.01) {
            delta += (deepCave && darkArea) ? 0.32f : (isNight && darkArea ? 0.18f : 0.02f);
        }

        if (darkArea && (isNight || deepCave)) {
            delta += 0.25f;
        }

        if (crouchingStill) {
            delta -= hasCharm ? 1.45f : 0.85f;
        } else if (!darkArea && !deepCave && !isNight) {
            delta -= hasCharm ? 1.1f : 0.65f;
        }

        if (delta > 0 && hasCharm) {
            delta *= 0.40f;
        }
        d.resonance = clamp(d.resonance + delta);

        int stage = getStage(d.resonance);
        if (stage > d.lastStage) {
            onStageEscalated(player, level, stage, now, d);
        }
        d.lastStage = stage;

        if (stage >= 1 && !player.isShiftKeyDown() && player.onGround()
                && player.getDeltaMovement().horizontalDistanceSqr() > 0.015
                && now >= d.nextStepSampleTick && d.echoes.size() < 6) {
            d.nextStepSampleTick = now + 50L + RNG.nextInt(40);
            long delay = 55L + RNG.nextInt(55);
            d.echoes.addLast(new EchoEvent(
                    level.getGameTime() + delay,
                    ModSounds.ECHO_WHISPER,
                    stage >= 2 ? 0.72f : 0.48f,
                    0.54f + RNG.nextFloat() * 0.15f
            ));
        }

        long worldTime = level.getGameTime();
        while (!d.echoes.isEmpty() && d.echoes.peekFirst().triggerTick <= worldTime) {
            EchoEvent ev = d.echoes.pollFirst();
            Vec3 back = getBehindPlayerPos(player, 2.4 + RNG.nextDouble() * 1.8);
            level.playSound(null, back.x, back.y, back.z, ev.sound, SoundSource.AMBIENT, ev.volume, ev.pitch);
            if (stage >= 2) {
                level.sendParticles(ParticleTypes.ASH, back.x, back.y + 0.3, back.z, 6, 0.2, 0.2, 0.2, 0.01);
            }
        }

        if (stage >= 1 && now >= d.nextAmbientTick) {
            d.nextAmbientTick = now + (stage == 3 ? 200L : stage == 2 ? 280L : 420L) + RNG.nextInt(140);
            Vec3 behind = getBehindPlayerPos(player, 5.5 + RNG.nextDouble() * 4.0);
            SoundEvent ambient = (RNG.nextFloat() < (stage == 1 ? 0.75f : 0.45f))
                    ? ModSounds.ECHO_WHISPER
                    : ModSounds.HOLLOW_TOLL;
            level.playSound(null, behind.x, behind.y + 1.0, behind.z, ambient, SoundSource.AMBIENT,
                    stage == 1 ? 0.42f : 0.68f, 0.75f + RNG.nextFloat() * 0.22f);

            if (RNG.nextFloat() < 0.60f) {
                String line = pickWhisper(stage);
                player.sendOverlayMessage(Component.literal(line).withStyle(
                        stage == 3 ? ChatFormatting.RED : (stage == 2 ? ChatFormatting.AQUA : ChatFormatting.GRAY),
                        ChatFormatting.ITALIC
                ));
            }
        }

        if (stage >= 2 && now >= d.nextTorchTick) {
            d.nextTorchTick = now + 260L + RNG.nextInt(180);
            trySnuffNearbyTorch(level, player);
        }

        if (stage >= 3 && now >= d.nextHeartbeatTick) {
            d.nextHeartbeatTick = now + 68L;
            level.playSound(null, player.getX(), player.getY(), player.getZ(),
                    ModSounds.HEARTBEAT_LOW, SoundSource.AMBIENT, 0.75f, 0.92f + RNG.nextFloat() * 0.14f);
            if (!player.hasEffect(MobEffects.DARKNESS)) {
                player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 60, 0, false, false, false));
            }
        }

        if (stage >= 2 && now >= d.nextWraithTick) {
            boolean stalker = stage >= 3;
            d.nextWraithTick = now + (stalker ? 380L : 520L) + RNG.nextInt(220);
            List<ChimeWraithEntity> existing = level.getEntitiesOfClass(
                    ChimeWraithEntity.class,
                    player.getBoundingBox().inflate(40.0),
                    e -> true
            );
            if (existing.isEmpty()) {
                spawnWraithNear(player, stalker);
            }
        }
    }

    private static void onStageEscalated(ServerPlayer player, ServerLevel level, int stage, long now, PlayerAcousticData d) {
        if (stage == 1) {
            d.nextAmbientTick = now + 60L;
            player.sendOverlayMessage(Component.literal(pickWhisper(1)).withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
        } else if (stage == 2) {
            level.playSound(null, player.getX(), player.getY(), player.getZ(),
                    ModSounds.HOLLOW_TOLL, SoundSource.AMBIENT, 0.65f, 0.85f);
            player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 36, 0, false, false, false));
            d.nextWraithTick = now + 120L;
            player.sendOverlayMessage(Component.literal(pickWhisper(2)).withStyle(ChatFormatting.AQUA, ChatFormatting.ITALIC));
        } else if (stage == 3) {
            level.playSound(null, player.getX(), player.getY(), player.getZ(),
                    ModSounds.HOLLOW_TOLL, SoundSource.HOSTILE, 1.0f, 0.72f);
            player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 90, 0, false, false, false));
            player.sendOverlayMessage(Component.literal(pickWhisper(3)).withStyle(ChatFormatting.RED, ChatFormatting.BOLD));
            d.nextWraithTick = now + 40L;
            d.nextHeartbeatTick = now + 20L;
        }
    }

    public static ChimeWraithEntity spawnWraithNear(ServerPlayer player, boolean stalkerMode) {
        ServerLevel level = player.level();
        Vec3 look = player.getViewVector(1.0f);
        Vec3 flatLook = new Vec3(look.x, 0.0, look.z);
        flatLook = flatLook.lengthSqr() < 1.0e-4 ? new Vec3(0, 0, 1) : flatLook.normalize();

        double baseAngle = Math.atan2(flatLook.z, flatLook.x);
        double offsetAngle = stalkerMode
                ? Math.PI + (RNG.nextDouble() - 0.5) * 1.4
                : (RNG.nextBoolean() ? 1.0 : -1.0) * (0.75 + RNG.nextDouble() * 0.45);
        double dist = stalkerMode ? (10.0 + RNG.nextDouble() * 3.5) : (13.0 + RNG.nextDouble() * 5.0);

        double tx = player.getX() + Math.cos(baseAngle + offsetAngle) * dist;
        double tz = player.getZ() + Math.sin(baseAngle + offsetAngle) * dist;
        int ty = findSafeSpawnY(level, (int) Math.floor(tx), (int) Math.floor(player.getY()), (int) Math.floor(tz));

        ChimeWraithEntity wraith = ModContent.CHIME_WRAITH.create(level, EntitySpawnReason.EVENT);
        if (wraith == null) return null;

        wraith.snapTo(tx, ty, tz, player.getYRot() + 180f, 0f);
        wraith.setStalkerMode(stalkerMode);
        wraith.setTargetPlayer(player.getUUID());
        level.addFreshEntity(wraith);

        level.sendParticles(ParticleTypes.ASH, tx, ty + 1.2, tz, 24, 0.5, 0.8, 0.5, 0.03);
        return wraith;
    }

    private static int findSafeSpawnY(ServerLevel level, int x, int baseY, int z) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int dy = 0; dy <= 6; dy++) {
            for (int sign : new int[]{1, -1}) {
                int y = baseY + dy * sign;
                m.set(x, y, z);
                BlockState feet = level.getBlockState(m);
                BlockState head = level.getBlockState(m.above());
                BlockState ground = level.getBlockState(m.below());
                if (feet.isAir() && head.isAir() && !ground.isAir()) {
                    return y;
                }
            }
        }
        return level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
    }

    private static void trySnuffNearbyTorch(ServerLevel level, ServerPlayer player) {
        BlockPos origin = player.blockPosition();
        for (int attempt = 0; attempt < 24; attempt++) {
            BlockPos check = origin.offset(RNG.nextInt(13) - 6, RNG.nextInt(5) - 2, RNG.nextInt(13) - 6);
            if (check.distSqr(origin) < 9.0) continue;
            BlockState state = level.getBlockState(check);
            if (state.is(Blocks.TORCH) || state.is(Blocks.WALL_TORCH)) {
                level.destroyBlock(check, true);
                level.playSound(null, check, SoundEvents.FIRE_EXTINGUISH, SoundSource.BLOCKS, 0.55f, 0.72f);
                level.sendParticles(ParticleTypes.SMOKE, check.getX() + 0.5, check.getY() + 0.5, check.getZ() + 0.5,
                        10, 0.15, 0.15, 0.15, 0.02);
                return;
            }
        }
    }

    private static Vec3 getBehindPlayerPos(ServerPlayer player, double distance) {
        Vec3 look = player.getViewVector(1.0f);
        Vec3 flatBack = new Vec3(-look.x, 0.0, -look.z);
        flatBack = flatBack.lengthSqr() < 1.0e-4 ? new Vec3(0, 0, -1) : flatBack.normalize();
        return player.position().add(flatBack.scale(distance));
    }

    private static String pickWhisper(int stage) {
        String[] pool = stage >= 3 ? STAGE3_WHISPERS : (stage == 2 ? STAGE2_WHISPERS : STAGE1_WHISPERS);
        return pool[RNG.nextInt(pool.length)];
    }

    private static float clamp(float value) {
        return Math.max(0.0f, Math.min(100.0f, value));
    }
}
