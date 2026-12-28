package com.apexray.mixin;

import com.apexray.ApexRayState;
import net.minecraft.client.Minecraft;
import net.minecraft.core.Holder;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(LivingEntity.class)
public class MixinLivingEntity {
    @Unique
    private static MobEffectInstance apexray$virtualNightVision;

    @Unique
    private boolean apexray$isLocalPlayer() {
        Minecraft mc = Minecraft.getInstance();
        return mc != null && mc.player != null && (Object) this == mc.player;
    }

    @Unique
    private static MobEffectInstance apexray$getVirtualNightVision() {
        if (apexray$virtualNightVision == null) {
            apexray$virtualNightVision = new MobEffectInstance(
                    MobEffects.NIGHT_VISION,
                    999999,
                    0,
                    true,
                    false,
                    false
            );
        }
        return apexray$virtualNightVision;
    }

    @Inject(
            method = "hasEffect(Lnet/minecraft/core/Holder;)Z",
            at = @At("HEAD"),
            cancellable = true
    )
    private void apexray$hasNightVision(Holder<MobEffect> effect, CallbackInfoReturnable<Boolean> cir) {
        if (ApexRayState.isActive() && MobEffects.NIGHT_VISION.equals(effect) && apexray$isLocalPlayer()) {
            cir.setReturnValue(true);
        }
    }

    @Inject(
            method = "getEffect(Lnet/minecraft/core/Holder;)Lnet/minecraft/world/effect/MobEffectInstance;",
            at = @At("RETURN"),
            cancellable = true
    )
    private void apexray$getNightVision(Holder<MobEffect> effect, CallbackInfoReturnable<MobEffectInstance> cir) {
        if (cir.getReturnValue() == null
                && ApexRayState.isActive()
                && MobEffects.NIGHT_VISION.equals(effect)
                && apexray$isLocalPlayer()) {
            cir.setReturnValue(apexray$getVirtualNightVision());
        }
    }
}
