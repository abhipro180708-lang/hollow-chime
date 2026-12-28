package dev.hollowchime.item;

import dev.hollowchime.entity.ChimeWraithEntity;
import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.TypedActionResult;
import net.minecraft.util.math.Box;
import net.minecraft.world.World;

import java.util.List;

/**
 * Original tool for Acoustic Memory Horror:
 * - Emits a clear copper-amethyst tuning pulse whose pitch reflects nearby Resonance tension.
 * - Banishes any Bell Wraith within 14 blocks in a burst of pale rings & ash.
 * - Gently lowers the player's Resonance level.
 */
public class TuningChimeItem extends Item {
    private static final int COOLDOWN_TICKS = 100; // 5 seconds
    private static final double BANISH_RADIUS = 14.0;

    public TuningChimeItem(Settings settings) {
        super(settings);
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);

        if (!world.isClient && world instanceof ServerWorld serverWorld && user instanceof ServerPlayerEntity serverPlayer) {
            float resonance = ResonanceManager.getResonance(serverPlayer);
            // Higher tension bends the tuning chime flatter & uneasier
            float pitch = 1.08f - (resonance / 100.0f) * 0.34f;

            serverWorld.playSound(
                    null,
                    user.getX(),
                    user.getY() + 1.0,
                    user.getZ(),
                    ModSounds.CHIME_PULSE,
                    SoundCategory.PLAYERS,
                    1.0f,
                    pitch
            );

            // Expanding ring of subtle acoustic sparkles
            int points = 20;
            for (int i = 0; i < points; i++) {
                double angle = (Math.PI * 2.0 * i) / points;
                double rx = Math.cos(angle) * 1.8;
                double rz = Math.sin(angle) * 1.8;
                serverWorld.spawnParticles(
                        ParticleTypes.SOUL_FIRE_FLAME,
                        user.getX() + rx,
                        user.getY() + 1.05,
                        user.getZ() + rz,
                        1,
                        0.0,
                        0.02,
                        0.0,
                        0.01
                );
            }

            Box area = user.getBoundingBox().expand(BANISH_RADIUS);
            List<ChimeWraithEntity> wraiths = serverWorld.getEntitiesByClass(ChimeWraithEntity.class, area, e -> true);
            int banished = 0;
            for (ChimeWraithEntity wraith : wraiths) {
                wraith.banishWithChime();
                banished++;
            }

            if (banished > 0) {
                ResonanceManager.addResonance(serverPlayer, -35.0f);
                serverPlayer.sendMessage(
                        Text.literal("The echo shatters in the clear ring.").formatted(Formatting.AQUA, Formatting.ITALIC),
                        true
                );
            } else {
                ResonanceManager.addResonance(serverPlayer, -14.0f);
                String hint;
                Formatting color;
                if (resonance < 25f) {
                    hint = "The air is still... for now.";
                    color = Formatting.GRAY;
                } else if (resonance < 50f) {
                    hint = "The chime hums unevenly behind you.";
                    color = Formatting.AQUA;
                } else if (resonance < 75f) {
                    hint = "Something nearby vibrates in answer.";
                    color = Formatting.LIGHT_PURPLE;
                } else {
                    hint = "The chime shudders violently in your hand!";
                    color = Formatting.RED;
                }
                serverPlayer.sendMessage(Text.literal(hint).formatted(color, Formatting.ITALIC), true);
            }

            user.getItemCooldownManager().set(this, COOLDOWN_TICKS);
            stack.damage(1, user, PlayerEntity.getSlotForHand(hand));
        }

        return TypedActionResult.success(stack, world.isClient);
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        tooltip.add(Text.translatable("tooltip.hollowchime.tuning_chime").formatted(Formatting.GRAY, Formatting.ITALIC));
    }
}
