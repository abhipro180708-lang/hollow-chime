package dev.apexboost.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.apexboost.ApexBoostPreset;
import dev.apexboost.ApexBoostState;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.minecraft.client.KeyMapping;
import net.minecraft.network.chat.Component;

public class ApexBoostClient implements ClientModInitializer {
    private static KeyMapping hudKey;
    private static KeyMapping presetKey;
    private static KeyMapping trimKey;
    private static boolean optionsInitialized = false;
    private static int hudRefreshTicks = 0;

    @Override
    public void onInitializeClient() {
        ApexBoostState.loadConfig();

        hudKey = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.apexboost.hud",
                InputConstants.Type.KEYSYM,
                296, // F7
                KeyMapping.Category.MISC
        ));
        presetKey = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.apexboost.preset",
                InputConstants.Type.KEYSYM,
                297, // F8
                KeyMapping.Category.MISC
        ));
        trimKey = KeyBindingHelper.registerKeyBinding(new KeyMapping(
                "key.apexboost.trim",
                InputConstants.Type.KEYSYM,
                298, // F9
                KeyMapping.Category.MISC
        ));

        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            if (!optionsInitialized && client.options != null) {
                optionsInitialized = true;
                ApexBoostState.applyCurrentPresetIfReady(client);
            }

            ApexBoostState.onClientTick(client);

            while (hudKey.consumeClick()) {
                ApexBoostState.toggleHud();
                if (client.player != null) {
                    client.player.displayClientMessage(Component.literal(
                            "§bApexBoost HUD §8» " + (ApexBoostState.isHudVisible() ? "§a§lON" : "§c§lOFF")
                    ), true);
                }
            }

            while (presetKey.consumeClick()) {
                ApexBoostState.cyclePreset(client);
                ApexBoostPreset p = ApexBoostState.getPreset();
                if (client.player != null) {
                    client.player.displayClientMessage(Component.literal(
                            "§b§lApexBoost §8» Preset: " + p.label +
                                    (p == ApexBoostPreset.OFF ? " §7(Vanilla Restored)" : "")
                    ), true);
                }
            }

            while (trimKey.consumeClick()) {
                long freedMb = ApexBoostState.trimMemoryMb();
                if (client.player != null) {
                    client.player.displayClientMessage(Component.literal(
                            "§b§lApexBoost §8» §aRAM Trimmed §7(Freed ~" + freedMb + " MB | Used " +
                                    ApexBoostState.getRamPercent() + "%)"
                    ), true);
                }
            }

            if (ApexBoostState.isHudVisible() && client.player != null && ++hudRefreshTicks >= 10) {
                hudRefreshTicks = 0;
                int fps = client.getFps();
                int low = ApexBoostState.getLowFps();
                int ram = ApexBoostState.getRamPercent();
                int culled = ApexBoostState.getLastCulledPerSec();
                String fpsColor = fps >= 60 ? "§a" : (fps >= 30 ? "§e" : "§c");
                String ramColor = ram < 70 ? "§b" : (ram < 85 ? "§e" : "§c");
                client.player.displayClientMessage(Component.literal(
                        "§b§lApexBoost §8| " + fpsColor + fps + " FPS §8(§7low " + low + "§8) §8| " +
                                "§7RAM " + ramColor + ram + "% §8| §7Saved §a" + culled + "/s §8| " +
                                ApexBoostState.getPreset().label
                ), true);
            }
        });
    }
}
