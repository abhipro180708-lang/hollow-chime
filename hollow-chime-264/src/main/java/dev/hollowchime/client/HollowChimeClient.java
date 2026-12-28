package dev.hollowchime.client;

import dev.hollowchime.HollowChimeMod;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.ModelLayerRegistry;
import net.minecraft.client.model.geom.ModelLayerLocation;

public class HollowChimeClient implements ClientModInitializer {
    public static final ModelLayerLocation CHIME_WRAITH_LAYER =
            new ModelLayerLocation(HollowChimeMod.id("chime_wraith"), "main");

    @Override
    public void onInitializeClient() {
        ModelLayerRegistry.registerModelLayer(CHIME_WRAITH_LAYER, ChimeWraithModel::createBodyLayer);
    }
}
