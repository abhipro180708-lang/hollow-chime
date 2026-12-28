package dev.hollowchime.mixin;

import dev.hollowchime.client.ChimeWraithRenderer;
import dev.hollowchime.entity.ChimeWraithEntity;
import dev.hollowchime.registry.ModContent;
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
    private static void apex$registerWraithRenderer(WritableRegistry<EntityRendererProvider<?>> registry, CallbackInfo ci) {
        ResourceKey<EntityRendererProvider<?>> key =
                ResourceKey.create(registry.key(), ModContent.WRAITH_KEY.identifier());
        EntityRendererProvider<ChimeWraithEntity> provider = ChimeWraithRenderer::new;
        Registry.register(registry, key, provider);
    }
}
