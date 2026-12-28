package dev.hollowchime.client;

import dev.hollowchime.HollowChimeMod;
import dev.hollowchime.registry.ModContent;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityModelLayerRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.render.entity.model.EntityModelLayer;

public class HollowChimeClient implements ClientModInitializer {
    public static final EntityModelLayer CHIME_WRAITH_LAYER =
            new EntityModelLayer(HollowChimeMod.id("chime_wraith"), "main");

    @Override
    public void onInitializeClient() {
        EntityModelLayerRegistry.registerModelLayer(CHIME_WRAITH_LAYER, ChimeWraithModel::getTexturedModelData);
        EntityRendererRegistry.register(ModContent.CHIME_WRAITH, ChimeWraithRenderer::new);
    }
}
