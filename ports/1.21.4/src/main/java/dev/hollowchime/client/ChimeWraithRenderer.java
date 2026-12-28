package dev.hollowchime.client;

import dev.hollowchime.HollowChimeMod;
import dev.hollowchime.entity.ChimeWraithEntity;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.util.Identifier;
import org.jetbrains.annotations.Nullable;

public class ChimeWraithRenderer extends MobEntityRenderer<ChimeWraithEntity, ChimeWraithRenderState, ChimeWraithModel> {
    private static final Identifier TEXTURE = HollowChimeMod.id("textures/entity/chime_wraith.png");

    public ChimeWraithRenderer(EntityRendererFactory.Context context) {
        super(context, new ChimeWraithModel(context.getPart(HollowChimeClient.CHIME_WRAITH_LAYER)), 0.45f);
    }

    @Override
    public ChimeWraithRenderState createRenderState() {
        return new ChimeWraithRenderState();
    }

    @Override
    public void updateRenderState(ChimeWraithEntity entity, ChimeWraithRenderState state, float tickDelta) {
        super.updateRenderState(entity, state, tickDelta);
        state.stalkerMode = entity.isStalkerMode();
    }

    @Override
    public Identifier getTexture(ChimeWraithRenderState state) {
        return TEXTURE;
    }

    @Nullable
    @Override
    protected RenderLayer getRenderLayer(ChimeWraithRenderState state, boolean showBody, boolean translucent, boolean showOutline) {
        return RenderLayer.getEntityTranslucent(TEXTURE);
    }
}
