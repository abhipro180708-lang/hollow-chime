package com.apexray.mixin;

import com.apexray.ApexRayState;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Pseudo
@Mixin(targets = "net.caffeinemc.mods.sodium.client.world.LevelSlice")
public class MixinSodiumLevelSlice {
    @Inject(
            method = "getBlockState(III)Lnet/minecraft/world/level/block/state/BlockState;",
            at = @At("RETURN"),
            cancellable = true,
            remap = false
    )
    private void apexray$modifyBlockState(int x, int y, int z, CallbackInfoReturnable<BlockState> cir) {
        if (!ApexRayState.isActive()) {
            return;
        }
        BlockState state = cir.getReturnValue();
        if (state == null || state.isAir()) {
            return;
        }
        if (!ApexRayState.isWhitelisted(state.getBlock())) {
            cir.setReturnValue(Blocks.AIR.defaultBlockState());
        }
    }

    @Inject(
            method = "getBlockState(Lnet/minecraft/core/BlockPos;)Lnet/minecraft/world/level/block/state/BlockState;",
            at = @At("RETURN"),
            cancellable = true,
            remap = false
    )
    private void apexray$modifyBlockStateFromPos(BlockPos pos, CallbackInfoReturnable<BlockState> cir) {
        if (!ApexRayState.isActive()) {
            return;
        }
        BlockState state = cir.getReturnValue();
        if (state == null || state.isAir()) {
            return;
        }
        if (!ApexRayState.isWhitelisted(state.getBlock())) {
            cir.setReturnValue(Blocks.AIR.defaultBlockState());
        }
    }
}
