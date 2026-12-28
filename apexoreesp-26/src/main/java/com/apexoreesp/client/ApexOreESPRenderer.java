package com.apexoreesp.client;

import com.apexoreesp.ApexOreESPState;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.gizmos.GizmoStyle;
import net.minecraft.gizmos.Gizmos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

public class ApexOreESPRenderer {
    private static final double MAX_DIST_SQ = 22500.0; // 150 blocks
    private static final int CHUNK_RADIUS = 9;
    private static final List<OreEntry> cachedOres = new ArrayList<>();
    private static int tickCounter = 0;

    public record OreEntry(BlockPos pos, int color) {}

    public static void onClientTick(Minecraft mc) {
        if (!ApexOreESPState.isActive()) {
            synchronized (cachedOres) {
                if (!cachedOres.isEmpty()) {
                    cachedOres.clear();
                }
            }
            return;
        }
        if (mc.level == null || mc.player == null) {
            return;
        }
        tickCounter++;
        if (tickCounter < 10 && !cachedOres.isEmpty()) {
            return;
        }
        tickCounter = 0;

        int pcx = mc.player.getBlockX() >> 4;
        int pcz = mc.player.getBlockZ() >> 4;
        BlockPos ppos = mc.player.blockPosition();
        List<OreEntry> found = new ArrayList<>();

        for (int cx = pcx - CHUNK_RADIUS; cx <= pcx + CHUNK_RADIUS; cx++) {
            for (int cz = pcz - CHUNK_RADIUS; cz <= pcz + CHUNK_RADIUS; cz++) {
                LevelChunk chunk = mc.level.getChunkSource().getChunk(cx, cz, ChunkStatus.FULL, false);
                if (chunk == null) {
                    continue;
                }
                LevelChunkSection[] sections = chunk.getSections();
                for (int si = 0; si < sections.length; si++) {
                    LevelChunkSection sec = sections[si];
                    if (sec == null || sec.hasOnlyAir() || !sec.maybeHas(ApexOreESPState::isTargetOreState)) {
                        continue;
                    }
                    int baseY = chunk.getSectionYFromSectionIndex(si) << 4;
                    int baseX = cx << 4;
                    int baseZ = cz << 4;
                    for (int x = 0; x < 16; x++) {
                        for (int y = 0; y < 16; y++) {
                            for (int z = 0; z < 16; z++) {
                                BlockState st = sec.getBlockState(x, y, z);
                                if (ApexOreESPState.isTargetOre(st.getBlock())) {
                                    BlockPos bp = new BlockPos(baseX + x, baseY + y, baseZ + z);
                                    if (bp.distSqr(ppos) <= MAX_DIST_SQ) {
                                        found.add(new OreEntry(bp, ApexOreESPState.getOreColor(st.getBlock())));
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        synchronized (cachedOres) {
            cachedOres.clear();
            cachedOres.addAll(found);
        }
    }

    public static void render(LevelRenderContext context) {
        if (!ApexOreESPState.isActive()) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) {
            return;
        }
        Camera camera = mc.gameRenderer.getMainCamera();
        Vec3 camPos = camera.position();
        Vec3 tracerStart = camPos.add(mc.player.getLookAngle().scale(0.35));

        List<OreEntry> snapshot;
        synchronized (cachedOres) {
            snapshot = new ArrayList<>(cachedOres);
        }
        for (OreEntry entry : snapshot) {
            BlockPos p = entry.pos();
            AABB box = new AABB(p.getX(), p.getY(), p.getZ(), p.getX() + 1, p.getY() + 1, p.getZ() + 1);
            if (camPos.distanceToSqr(box.getCenter()) > MAX_DIST_SQ) {
                continue;
            }
            Gizmos.cuboid(box, GizmoStyle.stroke(entry.color(), 2.5f)).setAlwaysOnTop();
            Gizmos.line(tracerStart, box.getCenter(), entry.color(), 1.8f).setAlwaysOnTop();
        }
    }
}
