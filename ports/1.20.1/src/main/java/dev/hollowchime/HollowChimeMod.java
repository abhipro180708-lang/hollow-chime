package dev.hollowchime;

import dev.hollowchime.command.HollowChimeCommands;
import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModContent;
import dev.hollowchime.registry.ModSounds;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class HollowChimeMod implements ModInitializer {
    public static final String MOD_ID = "hollowchime";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    public static Identifier id(String path) {
        return new Identifier(MOD_ID, path);
    }

    @Override
    public void onInitialize() {
        ModSounds.init();
        ModContent.init();
        HollowChimeCommands.register();

        ServerTickEvents.END_SERVER_TICK.register(ResonanceManager::tickServer);
        PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, blockEntity) -> {
            if (!world.isClient && player instanceof ServerPlayerEntity serverPlayer) {
                ResonanceManager.onBlockBroken(serverPlayer, pos);
            }
        });

        LOGGER.info("Hollow Chime (1.20.1) initialized. Listen closely...");
    }
}
