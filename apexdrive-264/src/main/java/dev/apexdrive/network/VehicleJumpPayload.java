package dev.apexdrive.network;

import dev.apexdrive.ApexDrive;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

public record VehicleJumpPayload(boolean jumpHeld) implements CustomPacketPayload {
    public static final CustomPacketPayload.Type<VehicleJumpPayload> TYPE =
            new CustomPacketPayload.Type<>(Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "vehicle_jump"));
    public static final StreamCodec<RegistryFriendlyByteBuf, VehicleJumpPayload> CODEC =
            StreamCodec.composite(ByteBufCodecs.BOOL, VehicleJumpPayload::jumpHeld, VehicleJumpPayload::new);

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
