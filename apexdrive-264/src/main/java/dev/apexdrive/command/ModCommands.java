package dev.apexdrive.command;

import com.mojang.brigadier.arguments.StringArgumentType;
import dev.apexdrive.entity.ApexVehicleEntity;
import dev.apexdrive.entity.VehicleType;
import dev.apexdrive.registry.ModEntities;
import dev.apexdrive.registry.ModItems;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.item.ItemStack;

public final class ModCommands {
    private ModCommands() {
    }

    public static void register() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
                dispatcher.register(Commands.literal("apexdrive")
                        .then(Commands.literal("give")
                                .requires(src -> src.getEntity() instanceof ServerPlayer sp && sp.isCreative())
                                .executes(ctx -> {
                                    ServerPlayer p = ctx.getSource().getPlayerOrException();
                                    p.getInventory().add(new ItemStack(ModItems.APEX_SADDLE, 1));
                                    p.getInventory().add(new ItemStack(ModItems.APEX_WRENCH, 1));
                                    ctx.getSource().sendSuccess(() -> Component.literal("§bApexDrive §8» §aGave Apex Saddle + Apex Wrench!"), false);
                                    return 1;
                                }))
                        .then(Commands.literal("spawn")
                                .requires(src -> src.getEntity() instanceof ServerPlayer sp && sp.isCreative())
                                .then(Commands.argument("type", StringArgumentType.word())
                                        .suggests((ctx, builder) -> {
                                            for (VehicleType vt : VehicleType.values()) {
                                                builder.suggest(vt.id);
                                            }
                                            return builder.buildFuture();
                                        })
                                        .executes(ctx -> {
                                            ServerPlayer p = ctx.getSource().getPlayerOrException();
                                            ServerLevel w = p.level();
                                            VehicleType vt = VehicleType.byId(StringArgumentType.getString(ctx, "type"));
                                            ApexVehicleEntity v = ModEntities.VEHICLE.create(w, EntitySpawnReason.COMMAND);
                                            if (v == null) {
                                                return 0;
                                            }
                                            v.initStandalone(vt);
                                            v.snapTo(p.getX(), p.getY(), p.getZ(), p.getYRot(), 0.0f);
                                            w.addFreshEntity(v);
                                            p.startRiding(v);
                                            ctx.getSource().sendSuccess(() -> Component.literal("§bApexDrive §8» §aSpawned §6"
                                                    + Component.translatable(vt.translationKey).getString()), false);
                                            return 1;
                                        })))
                        .then(Commands.literal("refuel")
                                .requires(src -> src.getEntity() instanceof ServerPlayer sp && sp.isCreative())
                                .executes(ctx -> {
                                    ServerPlayer p = ctx.getSource().getPlayerOrException();
                                    if (p.getVehicle() instanceof ApexVehicleEntity v) {
                                        v.setFuel(ApexVehicleEntity.MAX_FUEL);
                                        v.heal(v.getMaxHealth());
                                        ctx.getSource().sendSuccess(() -> Component.literal("§bApexDrive §8» §aRefueled & repaired to 100%!"), false);
                                        return 1;
                                    }
                                    ctx.getSource().sendFailure(Component.literal("Ride an ApexDrive vehicle first!"));
                                    return 0;
                                }))
                        .then(Commands.literal("info")
                                .executes(ctx -> {
                                    ServerPlayer p = ctx.getSource().getPlayerOrException();
                                    if (p.getVehicle() instanceof ApexVehicleEntity v) {
                                        String vName = Component.translatable(v.getVehicleType().translationKey).getString();
                                        ctx.getSource().sendSuccess(() -> Component.literal(
                                                "§b" + vName + " §7| HP: §f" + Math.round(v.getHealth()) + "/" + Math.round(v.getMaxHealth())
                                                        + " §7| Fuel: §f" + v.getFuelPercent() + "%"
                                                        + " §7| Stored Mob: §e" + (v.getStoredMobName().isEmpty() ? "Standalone" : v.getStoredMobName())
                                        ), false);
                                        return 1;
                                    }
                                    ctx.getSource().sendSuccess(() -> Component.literal("§bApexDrive §8» §7Use an §bApex Saddle §7on any non-boss mob!"), false);
                                    return 1;
                                }))
                )
        );
    }
}
