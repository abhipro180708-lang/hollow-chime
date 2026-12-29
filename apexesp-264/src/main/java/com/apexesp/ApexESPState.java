package com.apexesp;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.block.entity.BarrelBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.ChestBlockEntity;
import net.minecraft.world.level.block.entity.EnderChestBlockEntity;
import net.minecraft.world.level.block.entity.ShulkerBoxBlockEntity;
import net.minecraft.world.level.block.entity.SpawnerBlockEntity;
import net.minecraft.world.level.block.entity.TrappedChestBlockEntity;

public class ApexESPState {
    private static volatile boolean active = false;

    public static boolean isActive() {
        return active;
    }

    public static void toggle() {
        active = !active;
    }

    public static int getEntityColor(net.minecraft.world.entity.Entity entity) {
        if (entity instanceof Player) {
            return 0xFF00E5FF; // -16718337
        }
        MobCategory cat = entity.getType().getCategory();
        if (cat == MobCategory.MONSTER) {
            return 0xFFFF3333; // -52429
        }
        if (cat == MobCategory.CREATURE || cat == MobCategory.WATER_CREATURE || cat == MobCategory.AXOLOTLS) {
            return 0xFF34FF33; // -13369549
        }
        if (cat == MobCategory.AMBIENT || cat == MobCategory.WATER_AMBIENT) {
            return 0xFFFFFF55;
        }
        return 0xFFFFFFFF;
    }

    public static int getBlockEntityColor(BlockEntity be) {
        if (be instanceof ChestBlockEntity || be instanceof TrappedChestBlockEntity) {
            return 0xFFFF4500; // -47872
        }
        if (be instanceof EnderChestBlockEntity) {
            return 0xFFBA55D3; // -4565549
        }
        if (be instanceof BarrelBlockEntity) {
            return 0xFFD2691E; // -2987746
        }
        if (be instanceof ShulkerBoxBlockEntity) {
            return 0xFFFF1493; // -60269
        }
        if (be instanceof SpawnerBlockEntity) {
            return 0xFFFF0055; // -65451
        }
        return 0;
    }
}
