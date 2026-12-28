package dev.apexdrive.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.apexdrive.client.render.ApexVehicleRenderer;
import dev.apexdrive.entity.ApexVehicleEntity;
import dev.apexdrive.network.NitroPayload;
import dev.apexdrive.network.VehicleJumpPayload;
import dev.apexdrive.registry.ModEntities;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.KeyMapping;

public class ApexDriveClient implements ClientModInitializer {
    private static KeyMapping nitroKey;
    private static boolean lastJumpHeld = false;

    @Override
    public void onInitializeClient() {
        EntityRendererRegistry.register(ModEntities.VEHICLE, ApexVehicleRenderer::new);

        nitroKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.apexdrive.nitro",
                InputConstants.Type.KEYSYM,
                71,
                KeyMapping.Category.MISC
        ));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            if (client.player == null) {
                return;
            }
            if (client.player.getVehicle() instanceof ApexVehicleEntity vehicle) {
                boolean jumpHeld = client.options.keyJump.isDown();
                vehicle.setJumpHeld(jumpHeld);
                if (jumpHeld != lastJumpHeld) {
                    lastJumpHeld = jumpHeld;
                    ClientPlayNetworking.send(new VehicleJumpPayload(jumpHeld));
                }
                while (nitroKey.consumeClick()) {
                    ClientPlayNetworking.send(NitroPayload.INSTANCE);
                }
            } else if (lastJumpHeld) {
                lastJumpHeld = false;
            }
        });
    }
}
