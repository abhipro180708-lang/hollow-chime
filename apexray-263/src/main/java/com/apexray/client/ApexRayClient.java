package com.apexray.client;

import com.apexray.ApexRayState;
import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;

public class ApexRayClient implements ClientModInitializer {
    public static final String MOD_NAME = "ApexRay";
    public static final String AUTHOR = "Apex Abhi";

    private static KeyMapping toggleKey;

    @Override
    public void onInitializeClient() {
        toggleKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.apexray.toggle",
                InputConstants.Type.KEYBOARD,
                66,
                KeyMapping.Category.MISC
        ));

        ClientTickEvents.END_CLIENT_TICK.register(this::onEndTick);
    }

    private void onEndTick(Minecraft client) {
        while (toggleKey.consumeClick()) {
            ApexRayState.toggle();
            boolean active = ApexRayState.isActive();

            if (client.player != null) {
                String message = active
                        ? "§bApexRay §8» §a§lON §7(Night Vision + Fullbright)"
                        : "§bApexRay §8» §c§lOFF";
                client.player.sendOverlayMessage(Component.literal(message));
            }

            if (client.levelRenderer != null) {
                client.levelRenderer.resetLevelRenderData();
            }
        }
    }
}
