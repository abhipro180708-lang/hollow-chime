package com.apexray.mixin;

import com.apexray.ApexRayState;
import net.minecraft.client.renderer.LightmapRenderStateExtractor;
import net.minecraft.client.renderer.state.LightmapRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(LightmapRenderStateExtractor.class)
public class MixinLightmapRenderStateExtractor {
    @Unique
    private static boolean apexray$wasActive = false;

    @Inject(
            method = "extract(Lnet/minecraft/client/renderer/state/LightmapRenderState;F)V",
            at = @At("RETURN")
    )
    private void apexray$applyFullbrightLightmap(LightmapRenderState state, float partialTick, CallbackInfo ci) {
        if (ApexRayState.isActive()) {
            state.needsUpdate = true;
            state.nightVisionEffectIntensity = 1.0f;
            state.nightVisionColor = LightmapRenderStateExtractor.WHITE;
            state.darknessEffectScale = 0.0f;
            state.bossOverlayWorldDarkening = 0.0f;
            if (state.brightness < 1.0f) {
                state.brightness = 1.0f;
            }
            apexray$wasActive = true;
        } else if (apexray$wasActive) {
            state.needsUpdate = true;
            apexray$wasActive = false;
        }
    }
}
