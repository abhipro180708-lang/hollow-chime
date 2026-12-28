package dev.apexdrive.network;

import dev.apexdrive.ApexDrive;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;

public record NitroPayload() implements CustomPacketPayload {
    public static final NitroPayload INSTANCE = new NitroPayload();
    public static final CustomPacketPayload.Type<NitroPayload> TYPE =
            new CustomPacketPayload.Type<>(Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "nitro_boost"));
    public static final StreamCodec<RegistryFriendlyByteBuf, NitroPayload> CODEC =
            StreamCodec.unit(INSTANCE);

    @Override
    public Type<? extends CustomPacketPayload> type() {
        return TYPE;
    }
}
