package dev.echocompass;

import dev.echocompass.command.EchoCompassCommands;
import dev.echocompass.data.EchoState;
import dev.echocompass.registry.ModContent;
import dev.echocompass.registry.ModSounds;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class EchoCompassMod implements ModInitializer {
    public static final String MOD_ID = "echocompass";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MOD_ID, path);
    }

    @Override
    public void onInitialize() {
        ModSounds.init();
        ModContent.init();
        EchoCompassCommands.register();

        ServerLivingEntityEvents.AFTER_DEATH.register((entity, damageSource) -> {
            if (entity instanceof ServerPlayer sp) {
                String dim = sp.level().dimension().identifier().toString();
                EchoState.get(sp.level().getServer()).setDeath(sp.getUUID(), sp.blockPosition(), dim);
            }
        });

        LOGGER.info("Echo Compass (MC 26.x) initialized by apex abhi.");
    }
}
