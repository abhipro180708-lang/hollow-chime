package dev.apexdrive.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.apexdrive.ApexDrive;
import dev.apexdrive.entity.ApexProjectileEntity;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

public class ApexProjectileRenderer extends EntityRenderer<ApexProjectileEntity, ApexProjectileRenderState> {
    private final ModelPart rocketMesh;

    public ApexProjectileRenderer(EntityRendererProvider.Context context) {
        super(context);
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("core", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-2f, -2f, -5f, 4f, 4f, 10f), PartPose.ZERO);
        root.addOrReplaceChild("fins", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-4f, -0.5f, 2f, 8f, 1f, 3f)
                .texOffs(48, 32).addBox(-0.5f, -4f, 2f, 1f, 8f, 3f), PartPose.ZERO);
        this.rocketMesh = LayerDefinition.create(md, 64, 64).bakeRoot();
    }

    @Override
    public ApexProjectileRenderState createRenderState() {
        return new ApexProjectileRenderState();
    }

    @Override
    public void extractRenderState(ApexProjectileEntity entity, ApexProjectileRenderState state, float partialTick) {
        super.extractRenderState(entity, state, partialTick);
        state.style = entity.getStyle();
        state.yRot = Mth.rotLerp(partialTick, entity.yRotO, entity.getYRot());
        state.xRot = Mth.lerp(partialTick, entity.xRotO, entity.getXRot());
    }

    private static Identifier textureFor(ApexProjectileEntity.Style st) {
        String name = switch (st) {
            case CANNON -> "tank";
            case PLASMA_HOMING -> "hover";
            case TORPEDO -> "hydro";
            case BONE -> "skeleton";
            case VENOM -> "spider";
            case MORTAR -> "creeper";
            case LASER -> "rover";
            case FIREBALL -> "kart";
            default -> "buggy";
        };
        return Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "textures/entity/" + name + ".png");
    }

    @Override
    public void submit(ApexProjectileRenderState state, PoseStack poseStack,
                       SubmitNodeCollector collector, CameraRenderState cameraState) {
        poseStack.pushPose();
        poseStack.mulPose(Axis.YP.rotationDegrees(state.yRot));
        poseStack.mulPose(Axis.XP.rotationDegrees(-state.xRot));
        float s = (state.style == ApexProjectileEntity.Style.CANNON || state.style == ApexProjectileEntity.Style.MORTAR) ? 1.45f
                : (state.style == ApexProjectileEntity.Style.BONE || state.style == ApexProjectileEntity.Style.LASER) ? 0.72f : 1.0f;
        poseStack.scale(s, s, s);

        collector.submitModelPart(
                rocketMesh,
                poseStack,
                RenderTypes.entityCutout(textureFor(state.style)),
                0xF000F0,
                OverlayTexture.NO_OVERLAY,
                null,
                false,
                false
        );
        poseStack.popPose();
        super.submit(state, poseStack, collector, cameraState);
    }
}
