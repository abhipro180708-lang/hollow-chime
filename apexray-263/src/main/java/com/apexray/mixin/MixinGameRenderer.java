package com.apexray.mixin;

import com.apexray.ApexRayState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(GameRenderer.class)
public class MixinGameRenderer {
    @Inject(
            method = "getNightVisionScale(Lnet/minecraft/world/entity/LivingEntity;F)F",
            at = @At("HEAD"),
            cancellable = true
    )
    private static void apexray$forceNightVisionScale(LivingEntity entity, float partialTick, CallbackInfoReturnable<Float> cir) {
        if (!ApexRayState.isActive() || entity == null) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc != null && entity == mc.player) {
            cir.setReturnValue(1.0f);
        }
    }
}
