package dev.apexdrive.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.apexdrive.client.model.ApexVehicleModels;
import dev.apexdrive.entity.ApexVehicleEntity;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;

public class ApexVehicleRenderer extends EntityRenderer<ApexVehicleEntity, ApexVehicleRenderState> {
    private final ApexVehicleModels models = new ApexVehicleModels();

    public ApexVehicleRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.shadowRadius = 0.95f;
    }

    @Override
    public ApexVehicleRenderState createRenderState() {
        return new ApexVehicleRenderState();
    }

    @Override
    public void extractRenderState(ApexVehicleEntity entity, ApexVehicleRenderState state, float partialTick) {
        super.extractRenderState(entity, state, partialTick);
        state.vehicleType = entity.getVehicleType();
        state.bodyYaw = Mth.rotLerp(partialTick, entity.yBodyRotO, entity.yBodyRot);
        state.pitch = Mth.lerp(partialTick, entity.xRotO, entity.getXRot());
        state.wheelSpin = Mth.lerp(partialTick, entity.prevWheelSpin, entity.wheelSpin);
        state.propellerSpin = Mth.lerp(partialTick, entity.prevPropellerSpin, entity.propellerSpin);
        state.hurt = entity.hurtTime > 0;
    }

    @Override
    public void submit(ApexVehicleRenderState state, PoseStack poseStack,
                       SubmitNodeCollector collector, CameraRenderState cameraState) {
        ModelPart model = models.getModel(state.vehicleType);
        models.animate(state);

        poseStack.pushPose();
        poseStack.mulPose(Axis.YP.rotationDegrees(180.0f - state.bodyYaw));
        poseStack.scale(-1.0f, -1.0f, 1.0f);
        poseStack.translate(0.0f, -1.501f, 0.0f);

        if (state.vehicleType.canFly) {
            poseStack.mulPose(Axis.XP.rotationDegrees(Mth.clamp(state.pitch * 0.45f, -18f, 18f)));
        }

        int overlay = state.hurt ? (OverlayTexture.RED_OVERLAY_V << 16) : OverlayTexture.NO_OVERLAY;
        collector.submitModelPart(
                model,
                poseStack,
                RenderTypes.entityCutout(state.vehicleType.texture),
                state.lightCoords,
                overlay,
                null,
                false,
                false
        );
        poseStack.popPose();

        super.submit(state, poseStack, collector, cameraState);
    }
}
