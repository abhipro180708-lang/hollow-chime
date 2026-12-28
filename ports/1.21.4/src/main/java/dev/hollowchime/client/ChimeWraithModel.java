package dev.hollowchime.client;

import net.minecraft.client.model.Dilation;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.entity.model.EntityModel;
import net.minecraft.util.math.MathHelper;

public class ChimeWraithModel extends EntityModel<ChimeWraithRenderState> {
    private final ModelPart root;
    private final ModelPart belfryCage;
    private final ModelPart clapper;
    private final ModelPart cloakUpper;
    private final ModelPart cloakLower;
    private final ModelPart leftArm;
    private final ModelPart rightArm;
    private final ModelPart ribbon;

    public ChimeWraithModel(ModelPart modelPart) {
        super(modelPart, RenderLayer::getEntityTranslucent);
        this.root = modelPart.getChild("root");
        this.cloakUpper = this.root.getChild("cloak_upper");
        this.belfryCage = this.cloakUpper.getChild("belfry_cage");
        this.clapper = this.belfryCage.getChild("clapper");
        this.cloakLower = this.cloakUpper.getChild("cloak_lower");
        this.leftArm = this.cloakUpper.getChild("left_arm");
        this.rightArm = this.cloakUpper.getChild("right_arm");
        this.ribbon = this.cloakUpper.getChild("ribbon");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData modelData = new ModelData();
        ModelPartData root = modelData.getRoot().addChild("root", ModelPartBuilder.create(), ModelTransform.pivot(0.0f, 0.0f, 0.0f));

        ModelPartData cloakUpper = root.addChild(
                "cloak_upper",
                ModelPartBuilder.create().uv(0, 20).cuboid(-5.0f, 0.0f, -3.0f, 10.0f, 12.0f, 6.0f, Dilation.NONE),
                ModelTransform.pivot(0.0f, -2.0f, 0.0f)
        );

        ModelPartData belfryCage = cloakUpper.addChild(
                "belfry_cage",
                ModelPartBuilder.create().uv(0, 0).cuboid(-5.0f, -10.0f, -5.0f, 10.0f, 10.0f, 10.0f, Dilation.NONE),
                ModelTransform.pivot(0.0f, 0.0f, 0.0f)
        );

        belfryCage.addChild(
                "clapper",
                ModelPartBuilder.create().uv(42, 0).cuboid(-2.0f, -7.0f, -2.0f, 4.0f, 6.0f, 4.0f, Dilation.NONE),
                ModelTransform.pivot(0.0f, 0.0f, 0.0f)
        );

        cloakUpper.addChild(
                "cloak_lower",
                ModelPartBuilder.create().uv(0, 40).cuboid(-6.0f, 0.0f, -4.0f, 12.0f, 12.0f, 8.0f, Dilation.NONE),
                ModelTransform.pivot(0.0f, 11.0f, 0.0f)
        );

        cloakUpper.addChild(
                "left_arm",
                ModelPartBuilder.create().uv(36, 20).cuboid(-1.0f, 0.0f, -1.0f, 2.0f, 15.0f, 2.0f, Dilation.NONE),
                ModelTransform.pivot(6.0f, 1.0f, 0.0f)
        );

        cloakUpper.addChild(
                "right_arm",
                ModelPartBuilder.create().uv(36, 20).mirrored().cuboid(-1.0f, 0.0f, -1.0f, 2.0f, 15.0f, 2.0f, Dilation.NONE),
                ModelTransform.pivot(-6.0f, 1.0f, 0.0f)
        );

        cloakUpper.addChild(
                "ribbon",
                ModelPartBuilder.create().uv(48, 20).cuboid(-2.0f, 0.0f, 0.0f, 4.0f, 14.0f, 1.0f, Dilation.NONE),
                ModelTransform.pivot(0.0f, 1.0f, 3.2f)
        );

        return TexturedModelData.of(modelData, 64, 64);
    }

    @Override
    public void setAngles(ChimeWraithRenderState state) {
        super.setAngles(state);
        boolean stalker = state.stalkerMode;
        float speed = stalker ? 0.14f : 0.055f;
        float animationProgress = state.age;
        float limbDistance = state.limbFrequency;

        this.root.pivotY = -1.5f + MathHelper.sin(animationProgress * speed) * (stalker ? 1.8f : 1.0f);
        this.belfryCage.yaw = state.yawDegrees * MathHelper.RADIANS_PER_DEGREE;
        this.belfryCage.pitch = state.pitch * MathHelper.RADIANS_PER_DEGREE + (stalker ? 0.12f : 0.04f);
        this.belfryCage.roll = MathHelper.sin(animationProgress * (speed * 0.7f)) * (stalker ? 0.16f : 0.06f);
        this.clapper.roll = MathHelper.sin(animationProgress * (speed * 0.24f / 0.14f)) * (stalker ? 0.42f : 0.18f);
        this.clapper.pitch = MathHelper.cos(animationProgress * (speed * 1.1f)) * 0.08f;
        this.cloakLower.pitch = MathHelper.sin(animationProgress * speed) * 0.06f + state.limbAmplitudeMultiplier * 0.22f;
        this.ribbon.pitch = 0.18f + MathHelper.sin(animationProgress * (speed * 1.3f)) * 0.12f + state.limbAmplitudeMultiplier * 0.35f;

        float armRaise = stalker ? -0.58f : -0.08f;
        this.leftArm.pitch = armRaise + MathHelper.cos(animationProgress * speed) * 0.12f;
        this.rightArm.pitch = armRaise + MathHelper.sin(animationProgress * speed) * 0.12f;
        this.leftArm.roll = -0.14f + MathHelper.sin(animationProgress * 0.06f) * 0.05f;
        this.rightArm.roll = 0.14f - MathHelper.sin(animationProgress * 0.06f) * 0.05f;
    }
}
