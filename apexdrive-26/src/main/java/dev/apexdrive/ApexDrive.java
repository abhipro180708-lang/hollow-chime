package dev.apexdrive;

import dev.apexdrive.command.ModCommands;
import dev.apexdrive.entity.ApexVehicleEntity;
import dev.apexdrive.entity.VehicleType;
import dev.apexdrive.item.ApexSaddleItem;
import dev.apexdrive.network.NitroPayload;
import dev.apexdrive.network.VehicleFirePayload;
import dev.apexdrive.network.VehicleJumpPayload;
import dev.apexdrive.registry.ModEntities;
import dev.apexdrive.registry.ModItems;
import dev.apexdrive.registry.ModSounds;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.networking.v1.PayloadTypeRegistry;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class ApexDrive implements ModInitializer {
    public static final String MOD_ID = "apexdrive";
    public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

    @Override
    public void onInitialize() {
        ModSounds.register();
        ModEntities.register();
        ModItems.register();
        ModCommands.register();

        PayloadTypeRegistry.serverboundPlay().register(NitroPayload.TYPE, NitroPayload.CODEC);
        PayloadTypeRegistry.serverboundPlay().register(VehicleJumpPayload.TYPE, VehicleJumpPayload.CODEC);
        PayloadTypeRegistry.serverboundPlay().register(VehicleFirePayload.TYPE, VehicleFirePayload.CODEC);

        ServerPlayNetworking.registerGlobalReceiver(NitroPayload.TYPE, (payload, context) ->
                context.server().execute(() -> {
                    if (context.player().getVehicle() instanceof ApexVehicleEntity vehicle) {
                        vehicle.triggerNitro(context.player());
                    }
                })
        );
        ServerPlayNetworking.registerGlobalReceiver(VehicleJumpPayload.TYPE, (payload, context) ->
                context.server().execute(() -> {
                    if (context.player().getVehicle() instanceof ApexVehicleEntity vehicle) {
                        vehicle.setJumpHeld(payload.jumpHeld());
                    }
                })
        );
        ServerPlayNetworking.registerGlobalReceiver(VehicleFirePayload.TYPE, (payload, context) ->
                context.server().execute(() -> {
                    if (context.player().getVehicle() instanceof ApexVehicleEntity vehicle) {
                        vehicle.fireWeapon(context.player());
                    }
                })
        );

        UseEntityCallback.EVENT.register((player, level, hand, entity, hitResult) -> {
            if (hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
            if (!(player.getItemInHand(hand).getItem() instanceof ApexSaddleItem)) return InteractionResult.PASS;
            if (!(entity instanceof LivingEntity living) || VehicleType.isBlockedTarget(living)) return InteractionResult.PASS;
            if (level instanceof ServerLevel serverLevel) {
                return ApexSaddleItem.transformMob(serverLevel, player, hand, living) ? InteractionResult.SUCCESS : InteractionResult.FAIL;
            }
            return InteractionResult.SUCCESS;
        });

        LOGGER.info("ApexDrive v1.1.0 initialized — 13 armed mob-shaped vehicles ready!");
    }
}
