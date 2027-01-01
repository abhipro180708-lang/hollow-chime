package dev.apexboost.mixin;

import com.mojang.blaze3d.platform.FramerateLimitTracker;
import dev.apexboost.ApexBoostPreset;
import dev.apexboost.ApexBoostState;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(FramerateLimitTracker.class)
public class MixinFramerateLimitTracker {
    @Inject(method = "getFramerateLimit", at = @At("RETURN"), cancellable = true)
    private void apexboost$throttleWhenUnfocused(CallbackInfoReturnable<Integer> cir) {
        ApexBoostPreset preset = ApexBoostState.getPreset();
        if (preset == ApexBoostPreset.OFF) return;

        Minecraft mc = Minecraft.getInstance();
        if (mc != null && !mc.isWindowActive()) {
            int current = cir.getReturnValue();
            if (current <= 0 || current > preset.idleFpsLimit) {
                cir.setReturnValue(preset.idleFpsLimit);
            }
        }
    }
}
