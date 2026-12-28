package dev.hollowchime.horror;

import dev.hollowchime.entity.ChimeWraithEntity;
import dev.hollowchime.registry.ModContent;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvent;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.Heightmap;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.UUID;

/**
 * Original Acoustic-Memory Horror engine.
 *
 * Tracks each player's hidden Resonance (0..100) driven by their OWN actions
 * (sprinting, mining, staying in deep dark areas, or ringing a Cracked Bronze Bell).
 * Replays delayed, lower-pitched echoes of the player's own footsteps and block breaks
 * behind them, dims edge torches safely, whispers original clues, and wakes the Bell Wraith.
 */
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

    private static PlayerAcousticData data(ServerPlayerEntity player) {
        return PLAYER_DATA.computeIfAbsent(player.getUuid(), id -> new PlayerAcousticData());
    }

    public static float getResonance(ServerPlayerEntity player) {
        return data(player).resonance;
    }

    public static int getStage(float resonance) {
        if (resonance < 25f) return 0;
        if (resonance < 50f) return 1;
        if (resonance < 75f) return 2;
        return 3;
    }

    public static void setResonance(ServerPlayerEntity player, float value) {
        PlayerAcousticData d = data(player);
        d.resonance = clamp(value);
        d.lastStage = getStage(d.resonance);
    }

    public static void addResonance(ServerPlayerEntity player, float delta) {
        PlayerAcousticData d = data(player);
        if (delta > 0 && hasHushCharm(player)) {
            delta *= 0.40f; // Hush Charm dampens noise gain by 60%
        }
        d.resonance = clamp(d.resonance + delta);
    }

    public static void resetPlayer(ServerPlayerEntity player) {
        PlayerAcousticData d = data(player);
        d.resonance = 0.0f;
        d.lastStage = 0;
        d.echoes.clear();
        ServerWorld world = player.getServerWorld();
        List<ChimeWraithEntity> wraiths = world.getEntitiesByClass(
                ChimeWraithEntity.class,
                player.getBoundingBox().expand(48.0),
                e -> true
        );
        for (ChimeWraithEntity w : wraiths) {
            w.vanishQuietly(world);
        }
    }

    public static boolean hasHushCharm(ServerPlayerEntity player) {
        if (player.getOffHandStack().isOf(ModContent.HUSH_CHARM)) return true;
        for (int i = 0; i < player.getInventory().size(); i++) {
            ItemStack s = player.getInventory().getStack(i);
            if (s.isOf(ModContent.HUSH_CHARM)) return true;
        }
        return false;
    }

    /** Called by PlayerBlockBreakEvents.AFTER to record player mining echoes. */
    public static void onBlockBroken(ServerPlayerEntity player, BlockPos pos) {
        if (player.isSpectator()) return;
        ServerWorld world = player.getServerWorld();
        int light = world.getLightLevel(pos);
        float gain = (pos.getY() < 40 || light <= 5) ? 2.4f : 1.0f;
        addResonance(player, gain);

        PlayerAcousticData d = data(player);
        if (d.resonance >= 22f && d.echoes.size() < 6 && RNG.nextFloat() < 0.55f) {
            long delay = 60L + RNG.nextInt(60); // 3-6 seconds later behind you
            d.echoes.addLast(new EchoEvent(
                    world.getTime() + delay,
                    SoundEvents.BLOCK_STONE_BREAK,
                    0.55f,
                    0.55f + RNG.nextFloat() * 0.16f
            ));
        }
    }

    /** Called when player rings the cursed Cracked Bronze Bell block. */
    public static void onCrackedBellRung(ServerPlayerEntity player, BlockPos pos) {
        ServerWorld world = player.getServerWorld();
        addResonance(player, 36.0f);
        PlayerAcousticData d = data(player);
        int stage = getStage(d.resonance);
        player.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 45, 0, false, false, false));

        if (stage >= 2) {
            // Immediate eerie answer nearby
            spawnWraithNear(player, stage >= 3);
            d.nextWraithTick = world.getTime() + 20L * 25L;
        } else {
            player.sendMessage(
                    Text.literal("Something far below heard the bronze crack.")
                            .formatted(Formatting.DARK_AQUA, Formatting.ITALIC),
                    true
            );
        }
    }

    /** Main server tick loop (lightweight: only runs logic once every 10 ticks = 0.5s). */
    public static void tickServer(MinecraftServer server) {
        long globalTime = server.getOverworld().getTime();
        if (globalTime % 10 != 0) return;

        for (ServerPlayerEntity player : server.getPlayerManager().getPlayerList()) {
            if (!player.isAlive() || player.isSpectator()) continue;
            tickPlayer(player, globalTime);
        }
    }

    private static void tickPlayer(ServerPlayerEntity player, long now) {
        ServerWorld world = player.getServerWorld();
        PlayerAcousticData d = data(player);

        BlockPos pos = player.getBlockPos();
        boolean isNight = world.isNight() && world.getDimension().hasSkyLight();
        boolean deepCave = pos.getY() < 42;
        int blockLight = world.getLightLevel(pos);
        boolean darkArea = blockLight <= 5;
        boolean hasCharm = hasHushCharm(player);
        boolean crouchingStill = player.isSneaking() && player.getVelocity().horizontalLengthSquared() < 0.0025;

        // 1. Update Resonance organically (runs every 0.5s)
        float delta = 0.0f;
        if (player.isSprinting()) {
            delta += (isNight || deepCave || darkArea) ? 0.95f : 0.35f;
        } else if (player.getVelocity().horizontalLengthSquared() > 0.01) {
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

        // 2. Stage transition moments
        if (stage > d.lastStage) {
            onStageEscalated(player, world, stage, now, d);
        }
        d.lastStage = stage;

        // 3. Delayed footstep echo recording (signature original mechanic!)
        if (stage >= 1 && !player.isSneaking() && player.isOnGround()
                && player.getVelocity().horizontalLengthSquared() > 0.015
                && now >= d.nextStepSampleTick && d.echoes.size() < 6) {
            d.nextStepSampleTick = now + 50L + RNG.nextInt(40);
            long delay = 55L + RNG.nextInt(55); // 2.75 - 5.5s delay
            d.echoes.addLast(new EchoEvent(
                    world.getTime() + delay,
                    SoundEvents.BLOCK_GRAVEL_STEP,
                    stage >= 2 ? 0.72f : 0.48f,
                    0.54f + RNG.nextFloat() * 0.15f
            ));
        }

        // 4. Play queued echoes BEHIND the player!
        long worldTime = world.getTime();
        while (!d.echoes.isEmpty() && d.echoes.peekFirst().triggerTick <= worldTime) {
            EchoEvent ev = d.echoes.pollFirst();
            Vec3d back = getBehindPlayerPos(player, 2.4 + RNG.nextDouble() * 1.8);
            world.playSound(null, back.x, back.y, back.z, ev.sound, SoundCategory.AMBIENT, ev.volume, ev.pitch);
            if (stage >= 2) {
                world.spawnParticles(ParticleTypes.ASH, back.x, back.y + 0.3, back.z, 6, 0.2, 0.2, 0.2, 0.01);
            }
        }

        // 5. Stage-specific atmosphere & events
        if (stage >= 1 && now >= d.nextAmbientTick) {
            d.nextAmbientTick = now + (stage == 3 ? 200L : stage == 2 ? 280L : 420L) + RNG.nextInt(140);
            Vec3d behind = getBehindPlayerPos(player, 5.5 + RNG.nextDouble() * 4.0);
            SoundEvent ambient = (RNG.nextFloat() < (stage == 1 ? 0.75f : 0.45f))
                    ? ModSounds.ECHO_WHISPER
                    : ModSounds.HOLLOW_TOLL;
            world.playSound(null, behind.x, behind.y + 1.0, behind.z, ambient, SoundCategory.AMBIENT,
                    stage == 1 ? 0.42f : 0.68f,
                    0.75f + RNG.nextFloat() * 0.22f);

            if (RNG.nextFloat() < 0.60f) {
                String line = pickWhisper(stage);
                player.sendMessage(Text.literal(line).formatted(
                        stage == 3 ? Formatting.RED : (stage == 2 ? Formatting.AQUA : Formatting.GRAY),
                        Formatting.ITALIC
                ), true);
            }
        }

        // Safe torch snuffing behind/around the player in Stage 2+ (drops torch cleanly, never destroys base!)
        if (stage >= 2 && now >= d.nextTorchTick) {
            d.nextTorchTick = now + 260L + RNG.nextInt(180);
            trySnuffNearbyTorch(world, player);
        }

        // Subtle heartbeat + darkness pulse in Stage 3
        if (stage >= 3 && now >= d.nextHeartbeatTick) {
            d.nextHeartbeatTick = now + 68L;
            world.playSound(null, player.getX(), player.getY(), player.getZ(),
                    ModSounds.HEARTBEAT_LOW, SoundCategory.AMBIENT, 0.75f, 0.92f + RNG.nextFloat() * 0.14f);
            if (!player.hasStatusEffect(StatusEffects.DARKNESS)) {
                player.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 60, 0, false, false, false));
            }
        }

        // Bell Wraith manifestations
        if (stage >= 2 && now >= d.nextWraithTick) {
            boolean stalker = stage >= 3;
            d.nextWraithTick = now + (stalker ? 380L : 520L) + RNG.nextInt(220);
            List<ChimeWraithEntity> existing = world.getEntitiesByClass(
                    ChimeWraithEntity.class,
                    player.getBoundingBox().expand(40.0),
                    e -> true
            );
            if (existing.isEmpty()) {
                spawnWraithNear(player, stalker);
            }
        }
    }

    private static void onStageEscalated(ServerPlayerEntity player, ServerWorld world, int stage, long now, PlayerAcousticData d) {
        if (stage == 1) {
            d.nextAmbientTick = now + 60L;
            player.sendMessage(Text.literal(pickWhisper(1)).formatted(Formatting.GRAY, Formatting.ITALIC), true);
        } else if (stage == 2) {
            world.playSound(null, player.getX(), player.getY(), player.getZ(),
                    ModSounds.HOLLOW_TOLL, SoundCategory.AMBIENT, 0.65f, 0.85f);
            player.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 36, 0, false, false, false));
            d.nextWraithTick = now + 120L;
            player.sendMessage(Text.literal(pickWhisper(2)).formatted(Formatting.AQUA, Formatting.ITALIC), true);
        } else if (stage == 3) {
            world.playSound(null, player.getX(), player.getY(), player.getZ(),
                    ModSounds.HOLLOW_TOLL, SoundCategory.HOSTILE, 1.0f, 0.72f);
            player.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 90, 0, false, false, false));
            player.sendMessage(Text.literal(pickWhisper(3)).formatted(Formatting.RED, Formatting.BOLD), true);
            d.nextWraithTick = now + 40L;
            d.nextHeartbeatTick = now + 20L;
        }
    }

    public static ChimeWraithEntity spawnWraithNear(ServerPlayerEntity player, boolean stalkerMode) {
        ServerWorld world = player.getServerWorld();
        Vec3d look = player.getRotationVec(1.0f);
        Vec3d flatLook = new Vec3d(look.x, 0.0, look.z);
        if (flatLook.lengthSquared() < 1.0e-4) {
            flatLook = new Vec3d(0, 0, 1);
        } else {
            flatLook = flatLook.normalize();
        }

        // Watcher spawns at peripheral edge (~14-18 blocks off-center); Stalker spawns behind/flank (~10-13 blocks)
        double baseAngle = Math.atan2(flatLook.z, flatLook.x);
        double offsetAngle = stalkerMode
                ? Math.PI + (RNG.nextDouble() - 0.5) * 1.4
                : (RNG.nextBoolean() ? 1.0 : -1.0) * (0.75 + RNG.nextDouble() * 0.45);
        double dist = stalkerMode ? (10.0 + RNG.nextDouble() * 3.5) : (13.0 + RNG.nextDouble() * 5.0);

        double tx = player.getX() + Math.cos(baseAngle + offsetAngle) * dist;
        double tz = player.getZ() + Math.sin(baseAngle + offsetAngle) * dist;
        int ty = findSafeSpawnY(world, (int) Math.floor(tx), (int) Math.floor(player.getY()), (int) Math.floor(tz));

        ChimeWraithEntity wraith = ModContent.CHIME_WRAITH.create(world, SpawnReason.EVENT);
        if (wraith == null) return null;

        wraith.refreshPositionAndAngles(tx, ty, tz, player.getYaw() + 180f, 0f);
        wraith.setStalkerMode(stalkerMode);
        wraith.setTargetPlayer(player.getUuid());
        world.spawnEntity(wraith);

        world.spawnParticles(ParticleTypes.ASH, tx, ty + 1.2, tz, 24, 0.5, 0.8, 0.5, 0.03);
        return wraith;
    }

    private static int findSafeSpawnY(ServerWorld world, int x, int baseY, int z) {
        // Search near player's Y level first (works great in caves AND houses!)
        BlockPos.Mutable m = new BlockPos.Mutable();
        for (int dy = 0; dy <= 6; dy++) {
            for (int sign : new int[]{1, -1}) {
                int y = baseY + dy * sign;
                m.set(x, y, z);
                BlockState feet = world.getBlockState(m);
                BlockState head = world.getBlockState(m.up());
                BlockState ground = world.getBlockState(m.down());
                if (feet.isAir() && head.isAir() && ground.isSolidBlock(world, m.down())) {
                    return y;
                }
            }
        }
        return world.getTopY(Heightmap.Type.MOTION_BLOCKING_NO_LEAVES, x, z);
    }

    private static void trySnuffNearbyTorch(ServerWorld world, ServerPlayerEntity player) {
        BlockPos origin = player.getBlockPos();
        for (int attempt = 0; attempt < 24; attempt++) {
            BlockPos check = origin.add(
                    RNG.nextInt(13) - 6,
                    RNG.nextInt(5) - 2,
                    RNG.nextInt(13) - 6
            );
            if (check.getSquaredDistance(origin) < 9.0) continue; // Don't snuff right under player's nose
            BlockState state = world.getBlockState(check);
            if (state.isOf(Blocks.TORCH) || state.isOf(Blocks.WALL_TORCH)) {
                world.breakBlock(check, true); // Safely drops torch item so no base griefing!
                world.playSound(null, check, SoundEvents.BLOCK_FIRE_EXTINGUISH, SoundCategory.BLOCKS, 0.55f, 0.72f);
                world.spawnParticles(ParticleTypes.SMOKE, check.getX() + 0.5, check.getY() + 0.5, check.getZ() + 0.5,
                        10, 0.15, 0.15, 0.15, 0.02);
                return;
            }
        }
    }

    private static Vec3d getBehindPlayerPos(ServerPlayerEntity player, double distance) {
        Vec3d look = player.getRotationVec(1.0f);
        Vec3d flatBack = new Vec3d(-look.x, 0.0, -look.z);
        if (flatBack.lengthSquared() < 1.0e-4) {
            flatBack = new Vec3d(0, 0, -1);
        } else {
            flatBack = flatBack.normalize();
        }
        return player.getPos().add(flatBack.multiply(distance));
    }

    private static String pickWhisper(int stage) {
        String[] pool = stage >= 3 ? STAGE3_WHISPERS : (stage == 2 ? STAGE2_WHISPERS : STAGE1_WHISPERS);
        return pool[RNG.nextInt(pool.length)];
    }

    private static float clamp(float value) {
        return Math.max(0.0f, Math.min(100.0f, value));
    }
}
