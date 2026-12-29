package dev.apexdrive.mixin;

import dev.apexdrive.client.render.ApexProjectileRenderer;
import dev.apexdrive.client.render.ApexVehicleRenderer;
import dev.apexdrive.entity.ApexProjectileEntity;
import dev.apexdrive.entity.ApexVehicleEntity;
import dev.apexdrive.registry.ModEntities;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.EntityRenderers;
import net.minecraft.core.Registry;
import net.minecraft.core.WritableRegistry;
import net.minecraft.resources.ResourceKey;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(EntityRenderers.class)
public class MixinEntityRenderers {
    @Inject(method = "bootstrap(Lnet/minecraft/core/WritableRegistry;)V", at = @At("TAIL"))
    private static void apexdrive$registerEntityRenderers(WritableRegistry<EntityRendererProvider<?>> registry, CallbackInfo ci) {
        ResourceKey<EntityRendererProvider<?>> vehicleKey =
                ResourceKey.create(registry.key(), ModEntities.VEHICLE_KEY.identifier());
        EntityRendererProvider<ApexVehicleEntity> vehicleProvider = ApexVehicleRenderer::new;
        Registry.register(registry, vehicleKey, vehicleProvider);

        ResourceKey<EntityRendererProvider<?>> missileKey =
                ResourceKey.create(registry.key(), ModEntities.MISSILE_KEY.identifier());
        EntityRendererProvider<ApexProjectileEntity> missileProvider = ApexProjectileRenderer::new;
        Registry.register(registry, missileKey, missileProvider);
    }
}
