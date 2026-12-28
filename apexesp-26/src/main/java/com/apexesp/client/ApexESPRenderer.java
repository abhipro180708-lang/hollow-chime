package com.apexesp.client;

import com.apexesp.ApexESPState;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.gizmos.GizmoStyle;
import net.minecraft.gizmos.Gizmos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

public class ApexESPRenderer {
    private static final double MAX_DIST_SQ = 4096.0; // 64 blocks

    public static void render(LevelRenderContext context) {
        if (!ApexESPState.isActive()) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) {
            return;
        }
        Camera camera = mc.gameRenderer.getMainCamera();
        Vec3 camPos = camera.position();
        Vec3 tracerStart = camPos.add(mc.player.getLookAngle().scale(0.4));
        float partialTick = mc.getDeltaTracker().getGameTimeDeltaPartialTick(true);

        // Entities (players + mobs)
        for (Entity entity : mc.level.entitiesForRendering()) {
            if (entity == mc.player || !(entity instanceof LivingEntity) || !entity.isAlive()) {
                continue;
            }
            AABB box = entity.getBoundingBox().move(
                    entity.getPosition(partialTick).subtract(entity.position())
            );
            if (camPos.distanceToSqr(box.getCenter()) > MAX_DIST_SQ) {
                continue;
            }
            int color = ApexESPState.getEntityColor(entity);
            Gizmos.cuboid(box, GizmoStyle.stroke(color, 2.0f)).setAlwaysOnTop();
            Gizmos.line(tracerStart, box.getCenter(), color, 1.5f).setAlwaysOnTop();
        }

        // Block Entities (chests, barrels, shulkers, spawners)
        int pcx = mc.player.getBlockX() >> 4;
        int pcz = mc.player.getBlockZ() >> 4;
        for (int cx = pcx - 4; cx <= pcx + 4; cx++) {
            for (int cz = pcz - 4; cz <= pcz + 4; cz++) {
                LevelChunk chunk = mc.level.getChunkSource().getChunk(cx, cz, ChunkStatus.FULL, false);
                if (chunk == null) {
                    continue;
                }
                for (BlockEntity be : chunk.getBlockEntities().values()) {
                    int color = ApexESPState.getBlockEntityColor(be);
                    if (color == 0) {
                        continue;
                    }
                    BlockPos pos = be.getBlockPos();
                    AABB box = new AABB(pos.getX(), pos.getY(), pos.getZ(), pos.getX() + 1, pos.getY() + 1, pos.getZ() + 1);
                    if (camPos.distanceToSqr(box.getCenter()) > MAX_DIST_SQ) {
                        continue;
                    }
                    Gizmos.cuboid(box, GizmoStyle.stroke(color, 2.0f)).setAlwaysOnTop();
                    Gizmos.line(tracerStart, box.getCenter(), color, 1.5f).setAlwaysOnTop();
                }
            }
        }
    }
}
