package com.apexoreesp.client;

import com.apexoreesp.ApexOreESPState;
import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderEvents;
import net.minecraft.client.KeyMapping;
import net.minecraft.network.chat.Component;

public class ApexOreESPClient implements ClientModInitializer {
    private static KeyMapping toggleKey;

    @Override
    public void onInitializeClient() {
        toggleKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.apexoreesp.toggle",
                InputConstants.Type.KEYBOARD,
                78,
                KeyMapping.Category.MISC
        ));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (toggleKey.consumeClick()) {
                ApexOreESPState.toggle();
                boolean active = ApexOreESPState.isActive();
                if (client.player != null) {
                    client.player.sendOverlayMessage(Component.literal(
                            "§bApexOreESP §8» " + (active ? "§a§lON" : "§c§lOFF")
                    ));
                }
            }
            ApexOreESPRenderer.onClientTick(client);
        });

        LevelRenderEvents.BEFORE_GIZMOS.register(ApexOreESPRenderer::render);
    }
}
