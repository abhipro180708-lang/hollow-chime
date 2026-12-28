package dev.hollowchime.client;

import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;

public class ChimeWraithModel extends EntityModel<ChimeWraithRenderState> {
    private final ModelPart rootPart;
    private final ModelPart belfryCage;
    private final ModelPart clapper;
    private final ModelPart cloakUpper;
    private final ModelPart cloakLower;
    private final ModelPart leftArm;
    private final ModelPart rightArm;
    private final ModelPart ribbon;

    public ChimeWraithModel(ModelPart modelPart) {
        super(modelPart);
        this.rootPart = modelPart.getChild("root");
        this.cloakUpper = this.rootPart.getChild("cloak_upper");
        this.belfryCage = this.cloakUpper.getChild("belfry_cage");
        this.clapper = this.belfryCage.getChild("clapper");
        this.cloakLower = this.cloakUpper.getChild("cloak_lower");
        this.leftArm = this.cloakUpper.getChild("left_arm");
        this.rightArm = this.cloakUpper.getChild("right_arm");
        this.ribbon = this.cloakUpper.getChild("ribbon");
    }

    public static LayerDefinition createBodyLayer() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot().addOrReplaceChild("root", CubeListBuilder.create(), PartPose.offset(0.0f, 0.0f, 0.0f));

        PartDefinition cloakUpper = root.addOrReplaceChild(
                "cloak_upper",
                CubeListBuilder.create().texOffs(0, 20).addBox(-5.0f, 0.0f, -3.0f, 10.0f, 12.0f, 6.0f, CubeDeformation.NONE),
                PartPose.offset(0.0f, -2.0f, 0.0f)
        );

        PartDefinition belfryCage = cloakUpper.addOrReplaceChild(
                "belfry_cage",
                CubeListBuilder.create().texOffs(0, 0).addBox(-5.0f, -10.0f, -5.0f, 10.0f, 10.0f, 10.0f, CubeDeformation.NONE),
                PartPose.offset(0.0f, 0.0f, 0.0f)
        );

        belfryCage.addOrReplaceChild(
                "clapper",
                CubeListBuilder.create().texOffs(42, 0).addBox(-2.0f, -7.0f, -2.0f, 4.0f, 6.0f, 4.0f, CubeDeformation.NONE),
                PartPose.offset(0.0f, 0.0f, 0.0f)
        );

        cloakUpper.addOrReplaceChild(
                "cloak_lower",
                CubeListBuilder.create().texOffs(0, 40).addBox(-6.0f, 0.0f, -4.0f, 12.0f, 12.0f, 8.0f, CubeDeformation.NONE),
                PartPose.offset(0.0f, 11.0f, 0.0f)
        );

        cloakUpper.addOrReplaceChild(
                "left_arm",
                CubeListBuilder.create().texOffs(36, 20).addBox(-1.0f, 0.0f, -1.0f, 2.0f, 15.0f, 2.0f, CubeDeformation.NONE),
                PartPose.offset(6.0f, 1.0f, 0.0f)
        );

        cloakUpper.addOrReplaceChild(
                "right_arm",
                CubeListBuilder.create().texOffs(36, 20).mirror().addBox(-1.0f, 0.0f, -1.0f, 2.0f, 15.0f, 2.0f, CubeDeformation.NONE),
                PartPose.offset(-6.0f, 1.0f, 0.0f)
        );

        cloakUpper.addOrReplaceChild(
                "ribbon",
                CubeListBuilder.create().texOffs(48, 20).addBox(-2.0f, 0.0f, 0.0f, 4.0f, 14.0f, 1.0f, CubeDeformation.NONE),
                PartPose.offset(0.0f, 1.0f, 3.2f)
        );

        return LayerDefinition.create(mesh, 64, 64);
    }

    @Override
    public void setupAnim(ChimeWraithRenderState state) {
        super.setupAnim(state);
        boolean stalker = state.stalkerMode;
        float speed = stalker ? 0.14f : 0.055f;
        float t = state.ageInTicks;

        this.rootPart.y = -1.5f + Mth.sin(t * speed) * (stalker ? 1.8f : 1.0f);

        this.belfryCage.yRot = state.yRot * Mth.DEG_TO_RAD;
        this.belfryCage.xRot = state.xRot * Mth.DEG_TO_RAD + (stalker ? 0.12f : 0.04f);
        this.belfryCage.zRot = Mth.sin(t * (speed * 0.7f)) * (stalker ? 0.16f : 0.06f);

        this.clapper.zRot = Mth.sin(t * (stalker ? 0.24f : 0.09f)) * (stalker ? 0.42f : 0.18f);
        this.clapper.xRot = Mth.cos(t * (speed * 1.1f)) * 0.08f;

        this.cloakLower.xRot = Mth.sin(t * speed) * 0.06f + state.walkAnimationSpeed * 0.22f;
        this.ribbon.xRot = 0.18f + Mth.sin(t * (speed * 1.3f)) * 0.12f + state.walkAnimationSpeed * 0.35f;

        float armRaise = stalker ? -0.58f : -0.08f;
        this.leftArm.xRot = armRaise + Mth.cos(t * speed) * 0.12f;
        this.rightArm.xRot = armRaise + Mth.sin(t * speed) * 0.12f;
        this.leftArm.zRot = -0.14f + Mth.sin(t * 0.06f) * 0.05f;
        this.rightArm.zRot = 0.14f - Mth.sin(t * 0.06f) * 0.05f;
    }
}
