package dev.apexdrive.network;

import dev.apexdrive.ApexDrive;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

public record VehicleFirePayload() implements CustomPacketPayload {
    public static final VehicleFirePayload INSTANCE = new VehicleFirePayload();
    public static final CustomPacketPayload.Type<VehicleFirePayload> TYPE =
            new CustomPacketPayload.Type<>(Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "vehicle_fire"));
    public static final StreamCodec<RegistryFriendlyByteBuf, VehicleFirePayload> CODEC =
            StreamCodec.unit(INSTANCE);

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
