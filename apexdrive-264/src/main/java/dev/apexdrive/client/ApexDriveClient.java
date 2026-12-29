package dev.apexdrive.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.apexdrive.entity.ApexVehicleEntity;
import dev.apexdrive.network.NitroPayload;
import dev.apexdrive.network.VehicleFirePayload;
import dev.apexdrive.network.VehicleJumpPayload;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.KeyMapping;

public class ApexDriveClient implements ClientModInitializer {
    private static KeyMapping nitroKey;
    private static KeyMapping fireKey;
    private static boolean lastJumpHeld = false;
    private static boolean wasRiding = false;
    private static int clientFireDelay = 0;

    @Override
    public void onInitializeClient() {
        nitroKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.apexdrive.nitro", InputConstants.Type.KEYBOARD, 71, KeyMapping.Category.MISC
        ));
        fireKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.apexdrive.fire", InputConstants.Type.KEYBOARD, 86, KeyMapping.Category.MISC
        ));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            if (clientFireDelay > 0) clientFireDelay--;
            if (client.player == null) return;

            if (client.player.getVehicle() instanceof ApexVehicleEntity vehicle) {
                if (!wasRiding) {
                    wasRiding = true;
                    clientFireDelay = 12;
                }
                boolean jumpHeld = client.options.keyJump.isDown();
                vehicle.setJumpHeld(jumpHeld);
                if (jumpHeld != lastJumpHeld) {
                    lastJumpHeld = jumpHeld;
                    ClientPlayNetworking.send(new VehicleJumpPayload(jumpHeld));
                }
                while (nitroKey.consumeClick()) {
                    ClientPlayNetworking.send(NitroPayload.INSTANCE);
                }
                boolean wantsFire = (client.mouseHandler.isMouseGrabbed() && client.options.keyUse.isDown()) || fireKey.consumeClick();
                if (wantsFire && clientFireDelay <= 0) {
                    clientFireDelay = 4;
                    ClientPlayNetworking.send(VehicleFirePayload.INSTANCE);
                }
            } else {
                wasRiding = false;
                if (lastJumpHeld) {
                    lastJumpHeld = false;
                }
            }
        });
    }
}
