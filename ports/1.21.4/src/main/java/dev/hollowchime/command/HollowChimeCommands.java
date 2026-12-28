package dev.hollowchime.command;

import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.command.CommandManager;
import net.minecraft.server.command.ServerCommandSource;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.sound.SoundCategory;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

/**
 * Handy testing commands (especially great on Android / ZalithLauncher and for video showcases!):
 * - /hollowchime status
 * - /hollowchime stage <0|1|2|3>
 * - /hollowchime summon [watcher|stalker]
 * - /hollowchime bell
 * - /hollowchime reset
 */
public final class HollowChimeCommands {
    private HollowChimeCommands() {}

    public static void register() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
                dispatcher.register(CommandManager.literal("hollowchime")
                        .then(CommandManager.literal("status")
                                .executes(ctx -> {
                                    ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                    float r = ResonanceManager.getResonance(player);
                                    int s = ResonanceManager.getStage(r);
                                    boolean charm = ResonanceManager.hasHushCharm(player);
                                    ctx.getSource().sendFeedback(() -> Text.literal(
                                            String.format("[Hollow Chime] Resonance: %.1f/100 | Stage: %d | Hush Charm: %s",
                                                    r, s, charm ? "Active" : "None")
                                    ).formatted(Formatting.AQUA), false);
                                    return 1;
                                }))
                        .then(CommandManager.literal("stage")
                                .then(CommandManager.argument("level", IntegerArgumentType.integer(0, 3))
                                        .executes(ctx -> {
                                            ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                            int level = IntegerArgumentType.getInteger(ctx, "level");
                                            float target = switch (level) {
                                                case 0 -> 0f;
                                                case 1 -> 30f;
                                                case 2 -> 56f;
                                                default -> 84f;
                                            };
                                            // Set slightly below threshold then add if escalating so sound cue fires
                                            if (level > 0) {
                                                ResonanceManager.setResonance(player, target - 2f);
                                                ResonanceManager.addResonance(player, 3f);
                                            } else {
                                                ResonanceManager.resetPlayer(player);
                                            }
                                            ctx.getSource().sendFeedback(() -> Text.literal(
                                                    "[Hollow Chime] Stage set to " + level + " (Resonance ~" + (int) target + ")"
                                            ).formatted(Formatting.LIGHT_PURPLE), false);
                                            return 1;
                                        })))
                        .then(CommandManager.literal("summon")
                                .executes(ctx -> {
                                    ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                    ResonanceManager.spawnWraithNear(player, false);
                                    ctx.getSource().sendFeedback(() -> Text.literal(
                                            "[Hollow Chime] Summoned a Bell Wraith (Watcher)."
                                    ).formatted(Formatting.GRAY), false);
                                    return 1;
                                })
                                .then(CommandManager.argument("mode", StringArgumentType.word())
                                        .executes(ctx -> {
                                            ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                            String mode = StringArgumentType.getString(ctx, "mode");
                                            boolean stalker = mode.equalsIgnoreCase("stalker");
                                            ResonanceManager.spawnWraithNear(player, stalker);
                                            ctx.getSource().sendFeedback(() -> Text.literal(
                                                    "[Hollow Chime] Summoned a Bell Wraith (" + (stalker ? "Stalker" : "Watcher") + ")."
                                            ).formatted(stalker ? Formatting.RED : Formatting.GRAY), false);
                                            return 1;
                                        })))
                        .then(CommandManager.literal("bell")
                                .executes(ctx -> {
                                    ServerPlayerEntity player = ctx.getSource().getPlayerOrThrow();
                                    player.getServerWorld().playSound(null, player.getX(), player.getY(), player.getZ(),
                                            ModSounds.HOLLOW_TOLL, SoundCategory.HOSTILE, 1.0f, 0.78f);
                                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.DARKNESS, 65, 0, false, false, false));
                                    ctx.getSource().sendFeedback(() -> Text.literal(
                                            "[Hollow Chime] The hollow bell tolls..."
                                    ).formatted(Formatting.DARK_AQUA), false);
                                    return 1;
                                }))
                        .then(CommandManager.literal("reset")
                                .executes(ctx -> {
                                    ServerCommandSource src = ctx.getSource();
                                    ServerPlayerEntity player = src.getPlayerOrThrow();
                                    ResonanceManager.resetPlayer(player);
                                    src.sendFeedback(() -> Text.literal(
                                            "[Hollow Chime] Resonance reset to 0 and nearby Wraiths dispelled."
                                    ).formatted(Formatting.GREEN), false);
                                    return 1;
                                }))
                )
        );
    }
}
