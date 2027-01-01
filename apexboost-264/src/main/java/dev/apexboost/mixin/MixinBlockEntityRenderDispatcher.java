package dev.apexboost.mixin;

import dev.apexboost.ApexBoostPreset;
import dev.apexboost.ApexBoostState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderDispatcher;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.world.level.block.entity.BlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(BlockEntityRenderDispatcher.class)
public class MixinBlockEntityRenderDispatcher {
    @Inject(method = "tryExtractRenderState", at = @At("HEAD"), cancellable = true)
    private <E extends BlockEntity, S extends BlockEntityRenderState> void apexboost$cullDistantBlockEntities(
            E blockEntity,
            float partialTick,
            ModelFeatureRenderer.CrumblingOverlay crumblingOverlay,
            boolean isItem,
            CallbackInfoReturnable<S> cir
    ) {
        ApexBoostPreset preset = ApexBoostState.getPreset();
        if (preset == ApexBoostPreset.OFF) return;

        Minecraft mc = Minecraft.getInstance();
        if (blockEntity == null || mc.player == null) return;

        double distSq = blockEntity.getBlockPos().distToCenterSqr(
                mc.player.getX(), mc.player.getY(), mc.player.getZ()
        );
        if (distSq > preset.blockEntityCullDistSq) {
            ApexBoostState.recordBlockEntityCulled();
            cir.setReturnValue(null);
        }
    }
}
