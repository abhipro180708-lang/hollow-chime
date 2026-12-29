package dev.apexdrive.client.render;

import dev.apexdrive.entity.VehicleType;
import net.minecraft.client.renderer.entity.state.EntityRenderState;

public class ApexVehicleRenderState extends EntityRenderState {
    public VehicleType vehicleType = VehicleType.ROVER;
    public float bodyYaw = 0f;
    public float pitch = 0f;
    public float wheelSpin = 0f;
    public float propellerSpin = 0f;
    public boolean hurt = false;
}
