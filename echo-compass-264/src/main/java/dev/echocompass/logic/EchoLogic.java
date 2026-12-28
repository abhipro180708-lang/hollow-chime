package dev.echocompass.logic;

import dev.echocompass.data.EchoState;
import dev.echocompass.registry.ModSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.phys.Vec3;

public final class EchoLogic {
    private static final int SPAWNER_CHUNK_RADIUS = 3;
    private static final int SPAWNER_MAX_DIST_SQ = 48 * 48;

    private EchoLogic() {}

    public static void ping(ServerPlayer player) {
        ServerLevel level = player.level();
        EchoState state = EchoState.get(level.getServer());
        EchoState.PlayerEntry entry = state.getOrCreate(player.getUUID());
        String currentDim = level.dimension().identifier().toString();

        switch (entry.mode) {
            case DEATH -> pingTarget(
                    player, level, entry.deathPos, entry.deathDim, currentDim,
                    "Death Echo", ChatFormatting.AQUA, ParticleTypes.SOUL_FIRE_FLAME,
                    "No death echo recorded yet."
            );
            case HOME -> {
                BlockPos target = entry.homePos;
                String targetDim = entry.homeDim;
                if (target == null && player.getRespawnConfig() != null) {
                    var rd = player.getRespawnConfig().respawnData();
                    target = rd.pos();
                    targetDim = rd.dimension().identifier().toString();
                }
                pingTarget(
                        player, level, target, targetDim, currentDim,
                        "Home Anchor", ChatFormatting.GREEN, ParticleTypes.HAPPY_VILLAGER,
                        "No Home Anchor set (Sneak+Click a bed, campfire, or Anchor Chime)."
                );
            }
            case SPAWNER -> pingNearestSpawner(player, level);
        }
    }

    private static void pingTarget(
            ServerPlayer player,
            ServerLevel level,
            BlockPos target,
            String targetDim,
            String currentDim,
            String label,
            ChatFormatting color,
            ParticleOptions particle,
            String missingMsg
    ) {
        if (target == null || targetDim == null) {
            player.sendOverlayMessage(Component.literal(missingMsg).withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
            level.playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                    ModSounds.MODE_SWITCH, SoundSource.PLAYERS, 0.7f, 0.65f);
            return;
        }

        String prettyDim = prettyDimName(targetDim);
        if (!targetDim.equals(currentDim)) {
            player.sendOverlayMessage(
                    Component.literal(String.format("%s • In %s (%d, %d, %d)", label, prettyDim, target.getX(), target.getY(), target.getZ()))
                            .withStyle(color)
            );
            level.playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                    ModSounds.SONAR_PING, SoundSource.PLAYERS, 0.85f, 0.72f);
            return;
        }

        double dist = Math.sqrt(player.blockPosition().distSqr(target));
        String dir = cardinalDirection(player.blockPosition(), target);
        int dy = target.getY() - player.getBlockY();
        String elev = Math.abs(dy) >= 6 ? (dy > 0 ? String.format(" • %d↑", dy) : String.format(" • %d↓", -dy)) : "";

        float pitch = (float) Math.max(0.70, Math.min(1.45, 1.45 - (dist / 220.0) * 0.75));
        level.playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                ModSounds.SONAR_PING, SoundSource.PLAYERS, 1.0f, pitch);

        spawnDirectionalArc(level, player, target, particle);
        player.sendOverlayMessage(
                Component.literal(String.format("%s • %dm %s%s", label, Math.round(dist), dir, elev))
                        .withStyle(color, ChatFormatting.BOLD)
        );
    }

    private static void pingNearestSpawner(ServerPlayer player, ServerLevel level) {
        BlockPos origin = player.blockPosition();
        int chunkX = origin.getX() >> 4;
        int chunkZ = origin.getZ() >> 4;
        BlockPos nearest = null;
        double bestDistSq = SPAWNER_MAX_DIST_SQ;

        for (int cx = chunkX - SPAWNER_CHUNK_RADIUS; cx <= chunkX + SPAWNER_CHUNK_RADIUS; cx++) {
            for (int cz = chunkZ - SPAWNER_CHUNK_RADIUS; cz <= chunkZ + SPAWNER_CHUNK_RADIUS; cz++) {
                LevelChunk chunk = level.getChunkSource().getChunkNow(cx, cz);
                if (chunk == null) continue;
                for (BlockEntity be : chunk.getBlockEntities().values()) {
                    if (be instanceof SpawnerBlockEntity) {
                        double dSq = origin.distSqr(be.getBlockPos());
                        if (dSq < bestDistSq) {
                            bestDistSq = dSq;
                            nearest = be.getBlockPos().immutable();
                        }
                    }
                }
            }
        }

        if (nearest == null) {
            player.sendOverlayMessage(Component.literal("Spawner Sense • No spawner within 48m.").withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
            level.playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                    ModSounds.SPAWNER_SENSE, SoundSource.PLAYERS, 0.55f, 0.65f);
            return;
        }

        double dist = Math.sqrt(bestDistSq);
        String dir = cardinalDirection(origin, nearest);
        int dy = nearest.getY() - origin.getY();
        String elev = Math.abs(dy) >= 4 ? (dy > 0 ? String.format(" • %d↑", dy) : String.format(" • %d↓", -dy)) : "";
        float pitch = (float) Math.max(0.75, Math.min(1.38, 1.38 - (dist / 48.0) * 0.55));

        level.playSound(null, player.getX(), player.getY() + 1.0, player.getZ(),
                ModSounds.SPAWNER_SENSE, SoundSource.PLAYERS, 1.0f, pitch);
        spawnDirectionalArc(level, player, nearest, ParticleTypes.WITCH);
        player.sendOverlayMessage(
                Component.literal(String.format("Spawner • %dm %s%s", Math.round(dist), dir, elev))
                        .withStyle(ChatFormatting.LIGHT_PURPLE, ChatFormatting.BOLD)
        );
    }

    public static void spawnDirectionalArc(ServerLevel level, ServerPlayer player, BlockPos target, ParticleOptions particle) {
        Vec3 start = player.position().add(0.0, 1.15, 0.0);
        Vec3 toTarget = new Vec3(
                target.getX() + 0.5 - start.x,
                target.getY() + 0.5 - start.y,
                target.getZ() + 0.5 - start.z
        );
        if (toTarget.lengthSqr() < 1.0e-3) {
            level.sendParticles(particle, start.x, start.y + 0.5, start.z, 10, 0.35, 0.35, 0.35, 0.02);
            return;
        }
        Vec3 dir = toTarget.normalize();
        for (int i = 1; i <= 9; i++) {
            double dist = 0.75 + i * 0.58;
            double lift = Math.sin((i / 9.0) * Math.PI) * 0.45;
            level.sendParticles(particle,
                    start.x + dir.x * dist,
                    start.y + dir.y * dist + lift,
                    start.z + dir.z * dist,
                    1, 0.03, 0.03, 0.03, 0.0);
        }
    }

    public static String cardinalDirection(BlockPos from, BlockPos to) {
        double dx = to.getX() - from.getX();
        double dz = to.getZ() - from.getZ();
        if (Math.hypot(dx, dz) < 2.0) return "HERE";
        double angle = Math.toDegrees(Math.atan2(dx, -dz));
        if (angle < 0) angle += 360.0;
        String[] dirs = {"N", "NE", "E", "SE", "S", "SW", "W", "NW"};
        return dirs[(int) Math.round(angle / 45.0) % 8];
    }

    public static String prettyDimName(String dimId) {
        if (dimId.endsWith("overworld")) return "Overworld";
        if (dimId.endsWith("the_nether")) return "Nether";
        if (dimId.endsWith("the_end")) return "The End";
        int colon = dimId.indexOf(':');
        return colon >= 0 ? dimId.substring(colon + 1) : dimId;
    }
}
