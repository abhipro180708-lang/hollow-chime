package com.apexoreesp;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

public class ApexOreESPState {
    private static volatile boolean active = false;

    public static boolean isActive() {
        return active;
    }

    public static void toggle() {
        active = !active;
    }

    public static boolean isTargetOre(Block block) {
        return block == Blocks.DIAMOND_ORE
                || block == Blocks.DEEPSLATE_DIAMOND_ORE
                || block == Blocks.ANCIENT_DEBRIS
                || block == Blocks.DIAMOND_BLOCK
                || block == Blocks.NETHERITE_BLOCK;
    }

    public static boolean isTargetOreState(BlockState state) {
        return isTargetOre(state.getBlock());
    }

    public static int getOreColor(Block block) {
        if (block == Blocks.ANCIENT_DEBRIS || block == Blocks.NETHERITE_BLOCK) {
            return 0xFFFF4500; // -47872
        }
        return 0xFF00E5FF; // -16718337
    }
}
