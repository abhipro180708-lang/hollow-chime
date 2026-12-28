package dev.hollowchime.client;

import dev.hollowchime.HollowChimeMod;
import dev.hollowchime.entity.ChimeWraithEntity;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.MobRenderer;
import net.minecraft.resources.Identifier;

public class ChimeWraithRenderer extends MobRenderer<ChimeWraithEntity, ChimeWraithRenderState, ChimeWraithModel> {
    private static final Identifier TEXTURE = HollowChimeMod.id("textures/entity/chime_wraith.png");

    public ChimeWraithRenderer(EntityRendererProvider.Context context) {
        super(context, new ChimeWraithModel(context.bakeLayer(HollowChimeClient.CHIME_WRAITH_LAYER)), 0.45f);
    }

    @Override
    public ChimeWraithRenderState createRenderState() {
        return new ChimeWraithRenderState();
    }

    @Override
    public void extractRenderState(ChimeWraithEntity entity, ChimeWraithRenderState state, float partialTick) {
        super.extractRenderState(entity, state, partialTick);
        state.stalkerMode = entity.isStalkerMode();
    }

    @Override
    public Identifier getTextureLocation(ChimeWraithRenderState state) {
        return TEXTURE;
    }
}
