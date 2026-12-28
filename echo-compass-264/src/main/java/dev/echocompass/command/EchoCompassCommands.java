package dev.echocompass.command;

import com.mojang.brigadier.arguments.StringArgumentType;
import dev.echocompass.data.EchoState;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

public final class EchoCompassCommands {
    private EchoCompassCommands() {}

    public static void register() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
                dispatcher.register(Commands.literal("echocompass")
                        .then(Commands.literal("status").executes(ctx -> {
                            ServerPlayer sp = ctx.getSource().getPlayerOrException();
                            EchoState.PlayerEntry e = EchoState.get(sp.level().getServer()).getOrCreate(sp.getUUID());
                            String d = e.deathPos == null ? "None" : e.deathPos.toShortString() + " (" + e.deathDim + ")";
                            String h = e.homePos == null ? "None" : e.homePos.toShortString() + " (" + e.homeDim + ")";
                            ctx.getSource().sendSuccess(() -> Component.literal(
                                    "[Echo Compass] Mode: " + e.mode.displayName + " | Death: " + d + " | Home: " + h
                            ).withStyle(ChatFormatting.AQUA), false);
                            return 1;
                        }))
                        .then(Commands.literal("mode")
                                .then(Commands.argument("name", StringArgumentType.word()).executes(ctx -> {
                                    ServerPlayer sp = ctx.getSource().getPlayerOrException();
                                    EchoState.Mode m = EchoState.Mode.byName(StringArgumentType.getString(ctx, "name"));
                                    EchoState.get(sp.level().getServer()).setMode(sp.getUUID(), m);
                                    ctx.getSource().sendSuccess(() -> Component.literal(
                                            "[Echo Compass] Mode set to " + m.displayName
                                    ).withStyle(ChatFormatting.GREEN), false);
                                    return 1;
                                })))
                        .then(Commands.literal("setdeath").executes(ctx -> {
                            ServerPlayer sp = ctx.getSource().getPlayerOrException();
                            String dim = sp.level().dimension().identifier().toString();
                            EchoState.get(sp.level().getServer()).setDeath(sp.getUUID(), sp.blockPosition(), dim);
                            ctx.getSource().sendSuccess(() -> Component.literal(
                                    "[Echo Compass] Death Echo set to " + sp.blockPosition().toShortString()
                            ).withStyle(ChatFormatting.AQUA), false);
                            return 1;
                        }))
                        .then(Commands.literal("sethome").executes(ctx -> {
                            ServerPlayer sp = ctx.getSource().getPlayerOrException();
                            String dim = sp.level().dimension().identifier().toString();
                            EchoState.get(sp.level().getServer()).setHome(sp.getUUID(), sp.blockPosition(), dim);
                            ctx.getSource().sendSuccess(() -> Component.literal(
                                    "[Echo Compass] Home Anchor set to " + sp.blockPosition().toShortString()
                            ).withStyle(ChatFormatting.GREEN), false);
                            return 1;
                        }))
                )
        );
    }
}
