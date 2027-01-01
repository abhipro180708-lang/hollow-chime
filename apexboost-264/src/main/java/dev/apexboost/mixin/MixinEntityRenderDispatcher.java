package dev.apexboost.mixin;

import dev.apexboost.ApexBoostPreset;
import dev.apexboost.ApexBoostState;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.entity.boss.enderdragon.EnderDragon;
import net.minecraft.world.entity.boss.wither.WitherBoss;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(EntityRenderDispatcher.class)
public class MixinEntityRenderDispatcher {
    @Inject(method = "shouldRender", at = @At("HEAD"), cancellable = true)
    private <E extends Entity> void apexboost$cullDistantEntities(
            E entity,
            Frustum frustum,
            double camX,
            double camY,
            double camZ,
            float partialTick,
            CallbackInfoReturnable<Boolean> cir
    ) {
        ApexBoostPreset preset = ApexBoostState.getPreset();
        if (preset == ApexBoostPreset.OFF) return;

        Minecraft mc = Minecraft.getInstance();
        if (entity == null || entity == mc.player) return;
        if (entity instanceof Player || entity instanceof EnderDragon || entity instanceof WitherBoss) return;
        if (mc.player != null && entity == mc.player.getVehicle()) return;
        if (entity.hasCustomName()) return;

        double maxDistSq = (entity instanceof ItemEntity || entity instanceof ExperienceOrb)
                ? preset.itemCullDistSq
                : preset.entityCullDistSq;

        if (entity.distanceToSqr(camX, camY, camZ) > maxDistSq) {
            ApexBoostState.recordEntityCulled();
            cir.setReturnValue(false);
        }
    }
}
