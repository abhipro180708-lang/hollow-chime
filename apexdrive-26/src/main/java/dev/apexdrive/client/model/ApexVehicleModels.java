package dev.apexdrive.client.model;

import dev.apexdrive.client.render.ApexVehicleRenderState;
import dev.apexdrive.entity.VehicleType;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.util.Mth;

import java.util.EnumMap;
import java.util.Map;

public class ApexVehicleModels {
    private final Map<VehicleType, ModelPart> roots = new EnumMap<>(VehicleType.class);

    public ApexVehicleModels() {
        roots.put(VehicleType.BUGGY, buildBuggy().bakeRoot());
        roots.put(VehicleType.KART, buildKart().bakeRoot());
        roots.put(VehicleType.BIPLANE, buildBiplane().bakeRoot());
        roots.put(VehicleType.HYDRO, buildHydro().bakeRoot());
        roots.put(VehicleType.TANK, buildTank().bakeRoot());
        roots.put(VehicleType.HOVER, buildHover().bakeRoot());
        roots.put(VehicleType.ROVER, buildRover().bakeRoot());
    }

    public ModelPart getModel(VehicleType type) {
        return roots.getOrDefault(type, roots.get(VehicleType.ROVER));
    }

    public void animate(ApexVehicleRenderState state) {
        ModelPart root = getModel(state.vehicleType);
        if (root.hasChild("wheel_fl")) root.getChild("wheel_fl").xRot = -state.wheelSpin;
        if (root.hasChild("wheel_fr")) root.getChild("wheel_fr").xRot = -state.wheelSpin;
        if (root.hasChild("wheel_rl")) root.getChild("wheel_rl").xRot = -state.wheelSpin;
        if (root.hasChild("wheel_rr")) root.getChild("wheel_rr").xRot = -state.wheelSpin;

        if (root.hasChild("propeller")) {
            root.getChild("propeller").zRot = state.propellerSpin;
        }
        if (state.vehicleType == VehicleType.HOVER) {
            root.y = Mth.sin(state.ageInTicks * 0.16f) * 1.6f - 1.5f;
        } else if (state.vehicleType == VehicleType.HYDRO) {
            root.y = Mth.sin(state.ageInTicks * 0.12f) * 0.7f;
        } else {
            root.y = 0.0f;
        }
    }

    private static LayerDefinition buildBuggy() {
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("chassis", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-8f, -6f, -14f, 16f, 6f, 28f), PartPose.offset(0f, 18f, 0f));
        root.addOrReplaceChild("hood", CubeListBuilder.create()
                .texOffs(0, 4).addBox(-7f, -4f, -13f, 14f, 4f, 10f), PartPose.offset(0f, 12f, 0f));
        root.addOrReplaceChild("windshield", CubeListBuilder.create()
                .texOffs(32, 48).addBox(-7f, -6f, -4f, 14f, 6f, 2f), PartPose.offset(0f, 12f, 0f));
        root.addOrReplaceChild("rollbar", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-7f, -8f, 7f, 2f, 8f, 2f)
                .texOffs(48, 32).addBox(5f, -8f, 7f, 2f, 8f, 2f)
                .texOffs(48, 32).addBox(-7f, -8f, -3f, 14f, 2f, 12f), PartPose.offset(0f, 12f, 0f));
        root.addOrReplaceChild("lights", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-6f, -4f, -15f, 3f, 3f, 1f)
                .texOffs(32, 32).addBox(3f, -4f, -15f, 3f, 3f, 1f), PartPose.offset(0f, 17f, 0f));
        root.addOrReplaceChild("exhaust", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-5f, -2f, 14f, 3f, 3f, 3f)
                .texOffs(32, 32).addBox(2f, -2f, 14f, 3f, 3f, 3f), PartPose.offset(0f, 16f, 0f));
        root.addOrReplaceChild("bumper", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-9f, -2f, -16f, 18f, 3f, 2f), PartPose.offset(0f, 18f, 0f));
        addWheel(root, "wheel_fl", -10f, 19f, -9f, 4f, 9f, 9f);
        addWheel(root, "wheel_fr", 10f, 19f, -9f, 4f, 9f, 9f);
        addWheel(root, "wheel_rl", -10f, 19f, 9f, 4f, 9f, 9f);
        addWheel(root, "wheel_rr", 10f, 19f, 9f, 4f, 9f, 9f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildKart() {
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("chassis", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-7f, -4f, -13f, 14f, 4f, 26f), PartPose.offset(0f, 20f, 0f));
        root.addOrReplaceChild("nose", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-5f, -2f, -18f, 10f, 3f, 6f), PartPose.offset(0f, 19f, 0f));
        root.addOrReplaceChild("sidepods", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-10f, -3f, -6f, 3f, 3f, 13f)
                .texOffs(32, 0).addBox(7f, -3f, -6f, 3f, 3f, 13f), PartPose.offset(0f, 20f, 0f));
        root.addOrReplaceChild("seat_back", CubeListBuilder.create()
                .texOffs(0, 32).addBox(-5f, -7f, 3f, 10f, 7f, 3f), PartPose.offset(0f, 16f, 0f));
        root.addOrReplaceChild("wing", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-9f, -9f, 10f, 18f, 2f, 5f)
                .texOffs(48, 32).addBox(-5f, -7f, 11f, 2f, 7f, 2f)
                .texOffs(48, 32).addBox(3f, -7f, 11f, 2f, 7f, 2f), PartPose.offset(0f, 17f, 0f));
        root.addOrReplaceChild("thruster", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-3f, -2f, 13f, 6f, 3f, 3f), PartPose.offset(0f, 19f, 0f));
        addWheel(root, "wheel_fl", -9f, 21f, -9f, 3f, 6f, 6f);
        addWheel(root, "wheel_fr", 9f, 21f, -9f, 3f, 6f, 6f);
        addWheel(root, "wheel_rl", -9f, 20.5f, 9f, 4f, 7f, 7f);
        addWheel(root, "wheel_rr", 9f, 20.5f, 9f, 4f, 7f, 7f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildBiplane() {
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("fuselage", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-5f, -5f, -15f, 10f, 8f, 30f), PartPose.offset(0f, 15f, 0f));
        root.addOrReplaceChild("lower_wing", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-22f, -2f, -7f, 44f, 2f, 10f), PartPose.offset(0f, 16f, 0f));
        root.addOrReplaceChild("upper_wing", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-22f, -2f, -6f, 44f, 2f, 10f), PartPose.offset(0f, 5f, 0f));
        root.addOrReplaceChild("struts", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-14f, 6f, -3f, 2f, 9f, 2f)
                .texOffs(48, 32).addBox(12f, 6f, -3f, 2f, 9f, 2f), PartPose.offset(0f, 0f, 0f));
        root.addOrReplaceChild("tail", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-9f, -1f, 12f, 18f, 2f, 6f)
                .texOffs(0, 0).addBox(-1f, -8f, 12f, 2f, 8f, 6f), PartPose.offset(0f, 12f, 0f));
        root.addOrReplaceChild("windshield", CubeListBuilder.create()
                .texOffs(32, 48).addBox(-4f, -3f, -6f, 8f, 4f, 2f), PartPose.offset(0f, 10f, 0f));
        root.addOrReplaceChild("propeller", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-1.5f, -8f, -1f, 3f, 16f, 2f)
                .texOffs(32, 32).addBox(-1.5f, -1.5f, -2f, 3f, 3f, 2f), PartPose.offset(0f, 14f, -16f));
        root.addOrReplaceChild("gear", CubeListBuilder.create()
                .texOffs(0, 32).addBox(-7f, 19f, -8f, 3f, 5f, 5f)
                .texOffs(0, 32).addBox(4f, 19f, -8f, 3f, 5f, 5f), PartPose.offset(0f, 0f, 0f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildHydro() {
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("hull", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-10f, -5f, -10f, 20f, 6f, 26f), PartPose.offset(0f, 21f, 0f));
        root.addOrReplaceChild("bow", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-7f, -4f, -17f, 14f, 5f, 8f)
                .texOffs(32, 0).addBox(-4f, -3f, -22f, 8f, 4f, 6f), PartPose.offset(0f, 20f, 0f));
        root.addOrReplaceChild("deck", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-9f, -2f, -10f, 18f, 2f, 12f), PartPose.offset(0f, 16f, 0f));
        root.addOrReplaceChild("windshield", CubeListBuilder.create()
                .texOffs(32, 48).addBox(-8f, -5f, -3f, 16f, 5f, 2f), PartPose.offset(0f, 15f, 0f));
        root.addOrReplaceChild("fins", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-11f, -6f, 8f, 2f, 7f, 9f)
                .texOffs(32, 0).addBox(9f, -6f, 8f, 2f, 7f, 9f), PartPose.offset(0f, 19f, 0f));
        root.addOrReplaceChild("thrusters", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-6f, -3f, 16f, 4f, 4f, 3f)
                .texOffs(32, 32).addBox(2f, -3f, 16f, 4f, 4f, 3f), PartPose.offset(0f, 19f, 0f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildTank() {
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("hull", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-11f, -7f, -16f, 22f, 8f, 32f), PartPose.offset(0f, 19f, 0f));
        root.addOrReplaceChild("treads", CubeListBuilder.create()
                .texOffs(0, 32).addBox(-14f, -6f, -17f, 4f, 10f, 34f)
                .texOffs(0, 32).addBox(10f, -6f, -17f, 4f, 10f, 34f), PartPose.offset(0f, 20f, 0f));
        root.addOrReplaceChild("turret", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-8f, -7f, -6f, 16f, 7f, 16f), PartPose.offset(0f, 12f, 0f));
        root.addOrReplaceChild("cannon", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-2f, -2f, -22f, 4f, 4f, 18f)
                .texOffs(32, 32).addBox(-2.5f, -2.5f, -24f, 5f, 5f, 2f), PartPose.offset(0f, 9f, 0f));
        root.addOrReplaceChild("hatch", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-4f, -2f, -1f, 8f, 2f, 8f), PartPose.offset(0f, 5f, 0f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildHover() {
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-6f, -5f, -14f, 12f, 6f, 28f), PartPose.offset(0f, 17f, 0f));
        root.addOrReplaceChild("pods", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-12f, -3f, -12f, 5f, 4f, 20f)
                .texOffs(32, 0).addBox(7f, -3f, -12f, 5f, 4f, 20f), PartPose.offset(0f, 18f, 0f));
        root.addOrReplaceChild("glow_rails", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-11f, 1f, -10f, 3f, 2f, 18f)
                .texOffs(32, 32).addBox(8f, 1f, -10f, 3f, 2f, 18f), PartPose.offset(0f, 18f, 0f));
        root.addOrReplaceChild("windshield", CubeListBuilder.create()
                .texOffs(32, 48).addBox(-5f, -5f, -9f, 10f, 5f, 3f), PartPose.offset(0f, 12f, 0f));
        root.addOrReplaceChild("jet", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-4f, -3f, 14f, 8f, 5f, 4f), PartPose.offset(0f, 16f, 0f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildRover() {
        MeshDefinition md = new MeshDefinition();
        PartDefinition root = md.getRoot();
        root.addOrReplaceChild("body", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-8f, -6f, -12f, 16f, 7f, 24f), PartPose.offset(0f, 18f, 0f));
        root.addOrReplaceChild("stripe", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-8.2f, -4f, -10f, 16.4f, 2f, 20f), PartPose.offset(0f, 17f, 0f));
        root.addOrReplaceChild("dome", CubeListBuilder.create()
                .texOffs(32, 48).addBox(-5f, -4f, -9f, 10f, 4f, 7f), PartPose.offset(0f, 12f, 0f));
        root.addOrReplaceChild("antenna", CubeListBuilder.create()
                .texOffs(48, 32).addBox(5f, -10f, 8f, 1.5f, 10f, 1.5f)
                .texOffs(32, 32).addBox(4.2f, -12f, 7.2f, 3f, 3f, 3f), PartPose.offset(0f, 12f, 0f));
        root.addOrReplaceChild("lights", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-6f, -3f, -13f, 4f, 3f, 1f)
                .texOffs(32, 32).addBox(2f, -3f, -13f, 4f, 3f, 1f), PartPose.offset(0f, 17f, 0f));
        addWheel(root, "wheel_fl", -9.5f, 20f, -8f, 3f, 8f, 8f);
        addWheel(root, "wheel_fr", 9.5f, 20f, -8f, 3f, 8f, 8f);
        addWheel(root, "wheel_rl", -9.5f, 20f, 8f, 3f, 8f, 8f);
        addWheel(root, "wheel_rr", 9.5f, 20f, 8f, 3f, 8f, 8f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static void addWheel(PartDefinition root, String name, float x, float y, float z, float w, float h, float d) {
        root.addOrReplaceChild(name,
                CubeListBuilder.create()
                        .texOffs(0, 32)
                        .addBox(-w / 2f, -h / 2f, -d / 2f, w, h, d),
                PartPose.offset(x, y, z));
    }
}
