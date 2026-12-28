package com.apexray.mixin;

import com.apexray.ApexRayState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.OptionInstance;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(OptionInstance.class)
public class MixinOptionInstance<T> {
    @SuppressWarnings("unchecked")
    @Inject(method = "get()Ljava/lang/Object;", at = @At("RETURN"), cancellable = true)
    private void apexray$overrideGamma(CallbackInfoReturnable<T> cir) {
        if (!ApexRayState.isActive()) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc != null && mc.options != null && (Object) this == mc.options.gamma()) {
            cir.setReturnValue((T) Double.valueOf(16.0));
        }
    }
}
