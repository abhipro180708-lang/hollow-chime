package com.apexesp.client;

import com.apexesp.ApexESPState;
import com.mojang.blaze3d.platform.InputConstants;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderEvents;
import net.minecraft.client.KeyMapping;
import net.minecraft.network.chat.Component;

public class ApexESPClient implements ClientModInitializer {
    private static KeyMapping toggleKey;

    @Override
    public void onInitializeClient() {
        toggleKey = KeyMappingHelper.registerKeyMapping(new KeyMapping(
                "key.apexesp.toggle",
                InputConstants.Type.KEYBOARD,
                66,
                KeyMapping.Category.MISC
        ));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (toggleKey.consumeClick()) {
                ApexESPState.toggle();
                boolean active = ApexESPState.isActive();
                if (client.player != null) {
                    client.player.sendOverlayMessage(Component.literal(
                            "§bApexESP §8» " + (active ? "§a§lON" : "§c§lOFF")
                    ));
                }
            }
        });

        LevelRenderEvents.BEFORE_GIZMOS.register(ApexESPRenderer::render);
    }
}
