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

/**
 * 13 distinct mob-shaped 3D vehicle models — each silhouette immediately echoes its source mob:
 * Equine snout buggy, Razorback pig kart, Skyfeather beaked biplane, Tidalfin jetboat,
 * Ironhorn bull tank, Netherwing plasma jet, Blastcore Creeper-face mortar truck,
 * Arachno 6-legged spider walker, Fangstrike eared wolf ATV, Bouncetank slime pod,
 * Boneballista skeleton ribcage trike, Colossus golem twin-rocket rig, and Pocket Rover.
 */
public class ApexVehicleModels {
    private final Map<VehicleType, ModelPart> roots = new EnumMap<>(VehicleType.class);

    public ApexVehicleModels() {
        roots.put(VehicleType.BUGGY, buildBuggy().bakeRoot());
        roots.put(VehicleType.KART, buildKart().bakeRoot());
        roots.put(VehicleType.BIPLANE, buildBiplane().bakeRoot());
        roots.put(VehicleType.HYDRO, buildHydro().bakeRoot());
        roots.put(VehicleType.TANK, buildTank().bakeRoot());
        roots.put(VehicleType.HOVER, buildHover().bakeRoot());
        roots.put(VehicleType.CREEPER, buildCreeper().bakeRoot());
        roots.put(VehicleType.SPIDER, buildSpider().bakeRoot());
        roots.put(VehicleType.WOLF, buildWolf().bakeRoot());
        roots.put(VehicleType.SLIME, buildSlime().bakeRoot());
        roots.put(VehicleType.SKELETON, buildSkeleton().bakeRoot());
        roots.put(VehicleType.GOLEM, buildGolem().bakeRoot());
        roots.put(VehicleType.ROVER, buildRover().bakeRoot());
    }

    public ModelPart getModel(VehicleType type) {
        return roots.getOrDefault(type, roots.get(VehicleType.ROVER));
    }

    public void animate(ApexVehicleRenderState state) {
        ModelPart root = getModel(state.vehicleType);
        for (String w : new String[]{"wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr"}) {
            if (root.hasChild(w)) root.getChild(w).xRot = -state.wheelSpin;
        }
        if (root.hasChild("propeller")) {
            root.getChild("propeller").zRot = state.propellerSpin;
        }
        // Animated 6 mechanical spider legs
        if (state.vehicleType == VehicleType.SPIDER) {
            float swing = Mth.sin(state.wheelSpin * 1.4f) * 0.28f;
            if (root.hasChild("leg_l1")) root.getChild("leg_l1").yRot = swing;
            if (root.hasChild("leg_l2")) root.getChild("leg_l2").yRot = -swing;
            if (root.hasChild("leg_l3")) root.getChild("leg_l3").yRot = swing;
            if (root.hasChild("leg_r1")) root.getChild("leg_r1").yRot = -swing;
            if (root.hasChild("leg_r2")) root.getChild("leg_r2").yRot = swing;
            if (root.hasChild("leg_r3")) root.getChild("leg_r3").yRot = -swing;
        }
        if (state.vehicleType == VehicleType.HOVER) {
            root.y = Mth.sin(state.ageInTicks * 0.16f) * 1.6f - 1.5f;
        } else if (state.vehicleType == VehicleType.HYDRO) {
            root.y = Mth.sin(state.ageInTicks * 0.12f) * 0.7f;
        } else if (state.vehicleType == VehicleType.SLIME) {
            root.y = Math.abs(Mth.sin(state.ageInTicks * 0.15f)) * -1.4f;
        } else {
            root.y = 0.0f;
        }
    }

    private static void addWheel(PartDefinition root, String name, float x, float y, float z, float w, float h, float d) {
        root.addOrReplaceChild(name, CubeListBuilder.create().texOffs(0, 32).addBox(-w / 2f, -h / 2f, -d / 2f, w, h, d), PartPose.offset(x, y, z));
    }

    private static LayerDefinition buildBuggy() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("chassis", CubeListBuilder.create().texOffs(0, 0).addBox(-8f, -6f, -14f, 16f, 6f, 28f), PartPose.offset(0f, 18f, 0f));
        r.addOrReplaceChild("snout_hood", CubeListBuilder.create().texOffs(0, 4).addBox(-5.5f, -5f, -20f, 11f, 5f, 10f), PartPose.offset(0f, 13f, 0f));
        r.addOrReplaceChild("ears", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-6f, -11f, -6f, 2f, 6f, 3f)
                .texOffs(32, 0).addBox(4f, -11f, -6f, 2f, 6f, 3f), PartPose.offset(0f, 13f, 0f));
        r.addOrReplaceChild("rocket_pods", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-10f, -4f, -6f, 3f, 4f, 10f)
                .texOffs(48, 32).addBox(7f, -4f, -6f, 3f, 4f, 10f), PartPose.offset(0f, 14f, 0f));
        r.addOrReplaceChild("lights", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-4.5f, -3f, -21f, 2.5f, 2.5f, 1f)
                .texOffs(32, 32).addBox(2f, -3f, -21f, 2.5f, 2.5f, 1f), PartPose.offset(0f, 13f, 0f));
        addWheel(r, "wheel_fl", -10f, 19f, -9f, 4f, 9f, 9f);
        addWheel(r, "wheel_fr", 10f, 19f, -9f, 4f, 9f, 9f);
        addWheel(r, "wheel_rl", -10f, 19f, 9f, 4f, 9f, 9f);
        addWheel(r, "wheel_rr", 10f, 19f, 9f, 4f, 9f, 9f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildKart() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("chassis", CubeListBuilder.create().texOffs(0, 0).addBox(-7f, -4f, -12f, 14f, 5f, 24f), PartPose.offset(0f, 20f, 0f));
        // Pig-snout bumper!
        r.addOrReplaceChild("snout", CubeListBuilder.create().texOffs(32, 0).addBox(-5f, -4f, -16f, 10f, 4f, 4f), PartPose.offset(0f, 20f, 0f));
        r.addOrReplaceChild("nostrils", CubeListBuilder.create()
                .texOffs(0, 32).addBox(-3f, -3f, -17f, 2f, 2f, 1f)
                .texOffs(0, 32).addBox(1f, -3f, -17f, 2f, 2f, 1f), PartPose.offset(0f, 20f, 0f));
        r.addOrReplaceChild("wing", CubeListBuilder.create().texOffs(32, 0).addBox(-9f, -8f, 9f, 18f, 2f, 5f), PartPose.offset(0f, 17f, 0f));
        r.addOrReplaceChild("flame_cannon", CubeListBuilder.create().texOffs(32, 32).addBox(-2.5f, -3f, 12f, 5f, 4f, 4f), PartPose.offset(0f, 19f, 0f));
        addWheel(r, "wheel_fl", -9f, 21f, -8f, 3f, 6f, 6f);
        addWheel(r, "wheel_fr", 9f, 21f, -8f, 3f, 6f, 6f);
        addWheel(r, "wheel_rl", -9f, 20.5f, 8f, 4f, 7f, 7f);
        addWheel(r, "wheel_rr", 9f, 20.5f, 8f, 4f, 7f, 7f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildBiplane() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("fuselage", CubeListBuilder.create().texOffs(0, 0).addBox(-5f, -5f, -14f, 10f, 8f, 28f), PartPose.offset(0f, 15f, 0f));
        r.addOrReplaceChild("beak_nose", CubeListBuilder.create().texOffs(32, 32).addBox(-3f, -2f, -19f, 6f, 4f, 5f), PartPose.offset(0f, 14f, 0f));
        r.addOrReplaceChild("crest", CubeListBuilder.create().texOffs(32, 0).addBox(-1f, -9f, -12f, 2f, 4f, 8f), PartPose.offset(0f, 14f, 0f));
        r.addOrReplaceChild("lower_wing", CubeListBuilder.create().texOffs(32, 0).addBox(-22f, -2f, -7f, 44f, 2f, 10f), PartPose.offset(0f, 16f, 0f));
        r.addOrReplaceChild("upper_wing", CubeListBuilder.create().texOffs(32, 0).addBox(-22f, -2f, -6f, 44f, 2f, 10f), PartPose.offset(0f, 5f, 0f));
        r.addOrReplaceChild("wing_guns", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-13f, -1f, -12f, 2f, 2f, 8f)
                .texOffs(48, 32).addBox(11f, -1f, -12f, 2f, 2f, 8f), PartPose.offset(0f, 16f, 0f));
        r.addOrReplaceChild("tail", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-9f, -1f, 12f, 18f, 2f, 6f)
                .texOffs(0, 0).addBox(-1f, -8f, 12f, 2f, 8f, 6f), PartPose.offset(0f, 12f, 0f));
        r.addOrReplaceChild("propeller", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-1.5f, -8f, -1f, 3f, 16f, 2f), PartPose.offset(0f, 14f, -20f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildHydro() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("hull", CubeListBuilder.create().texOffs(0, 0).addBox(-10f, -5f, -10f, 20f, 6f, 26f), PartPose.offset(0f, 21f, 0f));
        r.addOrReplaceChild("bow", CubeListBuilder.create()
                .texOffs(0, 0).addBox(-7f, -4f, -18f, 14f, 5f, 8f)
                .texOffs(32, 0).addBox(-3f, -3f, -24f, 6f, 3f, 6f), PartPose.offset(0f, 20f, 0f));
        r.addOrReplaceChild("dorsal_fin", CubeListBuilder.create().texOffs(32, 0).addBox(-1.5f, -9f, 4f, 3f, 6f, 9f), PartPose.offset(0f, 17f, 0f));
        r.addOrReplaceChild("windshield", CubeListBuilder.create().texOffs(32, 48).addBox(-8f, -5f, -3f, 16f, 5f, 2f), PartPose.offset(0f, 15f, 0f));
        r.addOrReplaceChild("torpedo_tubes", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-12f, -3f, -4f, 3f, 3f, 12f)
                .texOffs(32, 32).addBox(9f, -3f, -4f, 3f, 3f, 12f), PartPose.offset(0f, 19f, 0f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildTank() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("hull", CubeListBuilder.create().texOffs(0, 0).addBox(-11f, -7f, -16f, 22f, 8f, 32f), PartPose.offset(0f, 19f, 0f));
        r.addOrReplaceChild("horns", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-13f, -5f, -22f, 3f, 4f, 7f)
                .texOffs(32, 32).addBox(10f, -5f, -22f, 3f, 4f, 7f), PartPose.offset(0f, 17f, 0f));
        r.addOrReplaceChild("treads", CubeListBuilder.create()
                .texOffs(0, 32).addBox(-14f, -6f, -17f, 4f, 10f, 34f)
                .texOffs(0, 32).addBox(10f, -6f, -17f, 4f, 10f, 34f), PartPose.offset(0f, 20f, 0f));
        r.addOrReplaceChild("turret", CubeListBuilder.create().texOffs(32, 0).addBox(-8f, -7f, -6f, 16f, 7f, 16f), PartPose.offset(0f, 12f, 0f));
        r.addOrReplaceChild("cannon", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-2f, -2f, -24f, 4f, 4f, 20f)
                .texOffs(32, 32).addBox(-2.8f, -2.8f, -26f, 5.6f, 5.6f, 2f), PartPose.offset(0f, 9f, 0f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildHover() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("body", CubeListBuilder.create().texOffs(0, 0).addBox(-6f, -5f, -14f, 12f, 6f, 28f), PartPose.offset(0f, 17f, 0f));
        r.addOrReplaceChild("wings", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-20f, -2f, -5f, 14f, 2f, 12f)
                .texOffs(32, 0).addBox(6f, -2f, -5f, 14f, 2f, 12f), PartPose.offset(0f, 16f, 0f));
        r.addOrReplaceChild("glow_pods", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-19f, -1f, -9f, 4f, 4f, 14f)
                .texOffs(32, 32).addBox(15f, -1f, -9f, 4f, 4f, 14f), PartPose.offset(0f, 17f, 0f));
        r.addOrReplaceChild("jet", CubeListBuilder.create().texOffs(32, 32).addBox(-4f, -3f, 14f, 8f, 5f, 4f), PartPose.offset(0f, 16f, 0f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildCreeper() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("base", CubeListBuilder.create().texOffs(0, 0).addBox(-10f, -7f, -12f, 20f, 8f, 24f), PartPose.offset(0f, 19f, 0f));
        // Tall iconic Creeper face armored cab!
        r.addOrReplaceChild("creeper_cab", CubeListBuilder.create().texOffs(32, 48).addBox(-7f, -12f, -11f, 14f, 12f, 12f), PartPose.offset(0f, 12f, 0f));
        // Roof-mounted angled TNT Mortar Tube
        r.addOrReplaceChild("mortar", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-3f, -10f, 2f, 6f, 10f, 6f)
                .texOffs(32, 32).addBox(-3.5f, -12f, 1.5f, 7f, 2f, 7f), PartPose.offsetAndRotation(0f, 12f, 3f, -0.38f, 0f, 0f));
        addWheel(r, "wheel_fl", -11.5f, 19f, -8f, 4f, 10f, 10f);
        addWheel(r, "wheel_fr", 11.5f, 19f, -8f, 4f, 10f, 10f);
        addWheel(r, "wheel_rl", -11.5f, 19f, 8f, 4f, 10f, 10f);
        addWheel(r, "wheel_rr", 11.5f, 19f, 8f, 4f, 10f, 10f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildSpider() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("abdomen", CubeListBuilder.create().texOffs(0, 0).addBox(-9f, -6f, 0f, 18f, 8f, 14f), PartPose.offset(0f, 17f, 0f));
        r.addOrReplaceChild("head_visor", CubeListBuilder.create().texOffs(32, 48).addBox(-7f, -5f, -13f, 14f, 7f, 12f), PartPose.offset(0f, 17f, 0f));
        r.addOrReplaceChild("venom_pods", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-9f, -2f, -15f, 3f, 3f, 5f)
                .texOffs(32, 32).addBox(6f, -2f, -15f, 3f, 3f, 5f), PartPose.offset(0f, 16f, 0f));
        // 6 articulated spider mech legs!
        for (int i = 0; i < 3; i++) {
            float z = -8f + i * 8f;
            r.addOrReplaceChild("leg_l" + (i + 1), CubeListBuilder.create().texOffs(0, 32).addBox(-16f, -1f, -1.5f, 16f, 3f, 3f), PartPose.offsetAndRotation(-8f, 16f, z, 0f, 0f, -0.36f));
            r.addOrReplaceChild("leg_r" + (i + 1), CubeListBuilder.create().texOffs(0, 32).addBox(0f, -1f, -1.5f, 16f, 3f, 3f), PartPose.offsetAndRotation(8f, 16f, z, 0f, 0f, 0.36f));
        }
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildWolf() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("chassis", CubeListBuilder.create().texOffs(0, 0).addBox(-7f, -5f, -13f, 14f, 6f, 26f), PartPose.offset(0f, 19f, 0f));
        r.addOrReplaceChild("wolf_snout", CubeListBuilder.create().texOffs(32, 0).addBox(-4f, -4f, -20f, 8f, 4f, 8f), PartPose.offset(0f, 19f, 0f));
        r.addOrReplaceChild("wolf_ears", CubeListBuilder.create()
                .texOffs(32, 0).addBox(-6.5f, -10f, -10f, 3f, 5f, 3f)
                .texOffs(32, 0).addBox(3.5f, -10f, -10f, 3f, 5f, 3f), PartPose.offset(0f, 15f, 0f));
        r.addOrReplaceChild("fang_blasters", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-9f, -3f, -15f, 2.5f, 2.5f, 8f)
                .texOffs(32, 32).addBox(6.5f, -3f, -15f, 2.5f, 2.5f, 8f), PartPose.offset(0f, 17f, 0f));
        addWheel(r, "wheel_fl", -9f, 20f, -9f, 3.5f, 8f, 8f);
        addWheel(r, "wheel_fr", 9f, 20f, -9f, 3.5f, 8f, 8f);
        addWheel(r, "wheel_rl", -9f, 20f, 9f, 3.5f, 8f, 8f);
        addWheel(r, "wheel_rr", 9f, 20f, 9f, 3.5f, 8f, 8f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildSlime() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("cube_shell", CubeListBuilder.create().texOffs(32, 48).addBox(-11f, -14f, -11f, 22f, 16f, 22f), PartPose.offset(0f, 22f, 0f));
        r.addOrReplaceChild("core", CubeListBuilder.create().texOffs(32, 32).addBox(-5f, -9f, -5f, 10f, 8f, 10f), PartPose.offset(0f, 22f, 0f));
        r.addOrReplaceChild("shock_ring", CubeListBuilder.create().texOffs(0, 32).addBox(-13f, -2f, -13f, 26f, 2f, 26f), PartPose.offset(0f, 24f, 0f));
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildSkeleton() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("frame", CubeListBuilder.create().texOffs(0, 0).addBox(-6f, -4f, -13f, 12f, 4f, 26f), PartPose.offset(0f, 20f, 0f));
        r.addOrReplaceChild("skull_grille", CubeListBuilder.create().texOffs(32, 48).addBox(-6f, -8f, -15f, 12f, 8f, 8f), PartPose.offset(0f, 19f, 0f));
        r.addOrReplaceChild("ribs", CubeListBuilder.create()
                .texOffs(48, 32).addBox(-8f, -9f, -3f, 16f, 2f, 2f)
                .texOffs(48, 32).addBox(-8f, -9f, 3f, 16f, 2f, 2f)
                .texOffs(48, 32).addBox(-8f, -9f, 9f, 16f, 2f, 2f), PartPose.offset(0f, 19f, 0f));
        r.addOrReplaceChild("ballista", CubeListBuilder.create()
                .texOffs(32, 32).addBox(-10f, -1f, -10f, 20f, 2f, 2f)
                .texOffs(48, 32).addBox(-1.5f, -1.5f, -18f, 3f, 3f, 14f), PartPose.offset(0f, 11f, -2f));
        addWheel(r, "wheel_fl", 0f, 20f, -14f, 4f, 8f, 8f); // trike front wheel!
        addWheel(r, "wheel_rl", -9f, 19.5f, 9f, 4f, 9f, 9f);
        addWheel(r, "wheel_rr", 9f, 19.5f, 9f, 4f, 9f, 9f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildGolem() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("torso", CubeListBuilder.create().texOffs(0, 0).addBox(-11f, -10f, -9f, 22f, 12f, 18f), PartPose.offset(0f, 19f, 0f));
        r.addOrReplaceChild("head_visor", CubeListBuilder.create().texOffs(32, 48).addBox(-6f, -6f, -11f, 12f, 7f, 8f), PartPose.offset(0f, 9f, 0f));
        // Twin heavy shoulder rocket pods!
        r.addOrReplaceChild("left_pod", CubeListBuilder.create().texOffs(32, 32).addBox(-17f, -9f, -7f, 6f, 7f, 14f), PartPose.offset(0f, 13f, 0f));
        r.addOrReplaceChild("right_pod", CubeListBuilder.create().texOffs(32, 32).addBox(11f, -9f, -7f, 6f, 7f, 14f), PartPose.offset(0f, 13f, 0f));
        addWheel(r, "wheel_fl", -12f, 20f, -6f, 5f, 10f, 10f);
        addWheel(r, "wheel_fr", 12f, 20f, -6f, 5f, 10f, 10f);
        addWheel(r, "wheel_rl", -12f, 20f, 7f, 5f, 10f, 10f);
        addWheel(r, "wheel_rr", 12f, 20f, 7f, 5f, 10f, 10f);
        return LayerDefinition.create(md, 64, 64);
    }

    private static LayerDefinition buildRover() {
        MeshDefinition md = new MeshDefinition(); PartDefinition r = md.getRoot();
        r.addOrReplaceChild("body", CubeListBuilder.create().texOffs(0, 0).addBox(-8f, -6f, -12f, 16f, 7f, 24f), PartPose.offset(0f, 18f, 0f));
        r.addOrReplaceChild("stripe", CubeListBuilder.create().texOffs(32, 0).addBox(-8.2f, -4f, -10f, 16.4f, 2f, 20f), PartPose.offset(0f, 17f, 0f));
        r.addOrReplaceChild("dome", CubeListBuilder.create().texOffs(32, 48).addBox(-5f, -4f, -9f, 10f, 4f, 7f), PartPose.offset(0f, 12f, 0f));
        r.addOrReplaceChild("blaster", CubeListBuilder.create().texOffs(32, 32).addBox(-2f, -2f, -18f, 4f, 3f, 8f), PartPose.offset(0f, 15f, 0f));
        addWheel(r, "wheel_fl", -9.5f, 20f, -8f, 3f, 8f, 8f);
        addWheel(r, "wheel_fr", 9.5f, 20f, -8f, 3f, 8f, 8f);
        addWheel(r, "wheel_rl", -9.5f, 20f, 8f, 3f, 8f, 8f);
        addWheel(r, "wheel_rr", 9.5f, 20f, 8f, 3f, 8f, 8f);
        return LayerDefinition.create(md, 64, 64);
    }
}
