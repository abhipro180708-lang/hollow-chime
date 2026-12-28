package dev.hollowchime.command;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;

public final class HollowChimeCommands {
    private HollowChimeCommands() {}

    public static void register() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
                dispatcher.register(Commands.literal("hollowchime")
                        .then(Commands.literal("status")
                                .executes(ctx -> {
                                    ServerPlayer player = ctx.getSource().getPlayerOrException();
                                    float r = ResonanceManager.getResonance(player);
                                    int s = ResonanceManager.getStage(r);
                                    boolean charm = ResonanceManager.hasHushCharm(player);
                                    ctx.getSource().sendSuccess(() -> Component.literal(
                                            String.format("[Hollow Chime] Resonance: %.1f/100 | Stage: %d | Hush Charm: %s",
                                                    r, s, charm ? "Active" : "None")
                                    ).withStyle(ChatFormatting.AQUA), false);
                                    return 1;
                                }))
                        .then(Commands.literal("stage")
                                .then(Commands.argument("level", IntegerArgumentType.integer(0, 3))
                                        .executes(ctx -> {
                                            ServerPlayer player = ctx.getSource().getPlayerOrException();
                                            int level = IntegerArgumentType.getInteger(ctx, "level");
                                            float target = switch (level) {
                                                case 0 -> 0f;
                                                case 1 -> 30f;
                                                case 2 -> 56f;
                                                default -> 84f;
                                            };
                                            if (level > 0) {
                                                ResonanceManager.setResonance(player, target - 2f);
                                                ResonanceManager.addResonance(player, 3f);
                                            } else {
                                                ResonanceManager.resetPlayer(player);
                                            }
                                            ctx.getSource().sendSuccess(() -> Component.literal(
                                                    "[Hollow Chime] Stage set to " + level + " (Resonance ~" + (int) target + ")"
                                            ).withStyle(ChatFormatting.LIGHT_PURPLE), false);
                                            return 1;
                                        })))
                        .then(Commands.literal("summon")
                                .executes(ctx -> {
                                    ServerPlayer player = ctx.getSource().getPlayerOrException();
                                    ResonanceManager.spawnWraithNear(player, false);
                                    ctx.getSource().sendSuccess(() -> Component.literal(
                                            "[Hollow Chime] Summoned a Bell Wraith (Watcher)."
                                    ).withStyle(ChatFormatting.GRAY), false);
                                    return 1;
                                })
                                .then(Commands.argument("mode", StringArgumentType.word())
                                        .executes(ctx -> {
                                            ServerPlayer player = ctx.getSource().getPlayerOrException();
                                            String mode = StringArgumentType.getString(ctx, "mode");
                                            boolean stalker = mode.equalsIgnoreCase("stalker");
                                            ResonanceManager.spawnWraithNear(player, stalker);
                                            ctx.getSource().sendSuccess(() -> Component.literal(
                                                    "[Hollow Chime] Summoned a Bell Wraith (" + (stalker ? "Stalker" : "Watcher") + ")."
                                            ).withStyle(stalker ? ChatFormatting.RED : ChatFormatting.GRAY), false);
                                            return 1;
                                        })))
                        .then(Commands.literal("bell")
                                .executes(ctx -> {
                                    ServerPlayer player = ctx.getSource().getPlayerOrException();
                                    player.level().playSound(null, player.getX(), player.getY(), player.getZ(),
                                            ModSounds.HOLLOW_TOLL, SoundSource.HOSTILE, 1.0f, 0.78f);
                                    player.addEffect(new MobEffectInstance(MobEffects.DARKNESS, 65, 0, false, false, false));
                                    ctx.getSource().sendSuccess(() -> Component.literal(
                                            "[Hollow Chime] The hollow bell tolls..."
                                    ).withStyle(ChatFormatting.DARK_AQUA), false);
                                    return 1;
                                }))
                        .then(Commands.literal("reset")
                                .executes(ctx -> {
                                    CommandSourceStack src = ctx.getSource();
                                    ServerPlayer player = src.getPlayerOrException();
                                    ResonanceManager.resetPlayer(player);
                                    src.sendSuccess(() -> Component.literal(
                                            "[Hollow Chime] Resonance reset to 0 and nearby Wraiths dispelled."
                                    ).withStyle(ChatFormatting.GREEN), false);
                                    return 1;
                                }))
                )
        );
    }
}
