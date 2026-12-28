package com.apexray;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;

import java.util.HashSet;
import java.util.Set;

public class ApexRayState {
    private static volatile boolean active = false;
    private static final Set<Block> WHITELIST = new HashSet<>();

    static {
        WHITELIST.add(Blocks.DIAMOND_ORE);
        WHITELIST.add(Blocks.DEEPSLATE_DIAMOND_ORE);
        WHITELIST.add(Blocks.DIAMOND_BLOCK);
        WHITELIST.add(Blocks.ANCIENT_DEBRIS);
        WHITELIST.add(Blocks.NETHERITE_BLOCK);
        WHITELIST.add(Blocks.GOLD_ORE);
        WHITELIST.add(Blocks.DEEPSLATE_GOLD_ORE);
        WHITELIST.add(Blocks.NETHER_GOLD_ORE);
        WHITELIST.add(Blocks.RAW_GOLD_BLOCK);
        WHITELIST.add(Blocks.GOLD_BLOCK);
        WHITELIST.add(Blocks.IRON_ORE);
        WHITELIST.add(Blocks.DEEPSLATE_IRON_ORE);
        WHITELIST.add(Blocks.RAW_IRON_BLOCK);
        WHITELIST.add(Blocks.IRON_BLOCK);
        WHITELIST.add(Blocks.EMERALD_ORE);
        WHITELIST.add(Blocks.DEEPSLATE_EMERALD_ORE);
        WHITELIST.add(Blocks.EMERALD_BLOCK);
        WHITELIST.add(Blocks.COAL_ORE);
        WHITELIST.add(Blocks.DEEPSLATE_COAL_ORE);
        WHITELIST.add(Blocks.COPPER_ORE);
        WHITELIST.add(Blocks.DEEPSLATE_COPPER_ORE);
        WHITELIST.add(Blocks.LAPIS_ORE);
        WHITELIST.add(Blocks.DEEPSLATE_LAPIS_ORE);
        WHITELIST.add(Blocks.REDSTONE_ORE);
        WHITELIST.add(Blocks.DEEPSLATE_REDSTONE_ORE);
        WHITELIST.add(Blocks.CHEST);
        WHITELIST.add(Blocks.TRAPPED_CHEST);
        WHITELIST.add(Blocks.ENDER_CHEST);
        WHITELIST.add(Blocks.BARREL);
        WHITELIST.add(Blocks.SPAWNER);
        WHITELIST.add(Blocks.LAVA);
        WHITELIST.add(Blocks.AMETHYST_BLOCK);
    }

    public static boolean isActive() {
        return active;
    }

    public static void toggle() {
        active = !active;
    }

    public static void setActive(boolean value) {
        active = value;
    }

    public static boolean isWhitelisted(Block block) {
        return WHITELIST.contains(block);
    }
}
