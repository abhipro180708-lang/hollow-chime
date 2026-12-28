package dev.hollowchime.client;

import dev.hollowchime.HollowChimeMod;
import dev.hollowchime.entity.ChimeWraithEntity;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.util.Identifier;
import org.jetbrains.annotations.Nullable;

public class ChimeWraithRenderer extends MobEntityRenderer<ChimeWraithEntity, ChimeWraithModel> {
    private static final Identifier TEXTURE = HollowChimeMod.id("textures/entity/chime_wraith.png");

    public ChimeWraithRenderer(EntityRendererFactory.Context context) {
        super(context, new ChimeWraithModel(context.getPart(HollowChimeClient.CHIME_WRAITH_LAYER)), 0.45f);
    }

    @Override
    public Identifier getTexture(ChimeWraithEntity entity) {
        return TEXTURE;
    }

    @Nullable
    @Override
    protected RenderLayer getRenderLayer(ChimeWraithEntity entity, boolean showBody, boolean translucent, boolean showOutline) {
        return RenderLayer.getEntityTranslucent(TEXTURE);
    }
}
