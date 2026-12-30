package dev.doomsdaymenu.client;

import dev.doomsdaymenu.DoomsdayState;
import net.fabricmc.api.ClientModInitializer;

public class DoomsdayMenuClient implements ClientModInitializer {
    public static final String MOD_ID = "doomsdaymenu";

    @Override
    public void onInitializeClient() {
        DoomsdayState.load();
    }
}
