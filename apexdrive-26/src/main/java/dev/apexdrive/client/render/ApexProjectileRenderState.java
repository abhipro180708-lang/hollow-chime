package dev.apexdrive.client.render;

import dev.apexdrive.entity.ApexProjectileEntity;
import net.minecraft.client.renderer.entity.state.EntityRenderState;

public class ApexProjectileRenderState extends EntityRenderState {
    public ApexProjectileEntity.Style style = ApexProjectileEntity.Style.ROCKET;
    public float yRot = 0f;
    public float xRot = 0f;
}
