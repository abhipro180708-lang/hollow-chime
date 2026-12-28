package dev.hollowchime.item;

import dev.hollowchime.entity.ChimeWraithEntity;
import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

import java.util.List;
import java.util.function.Consumer;

public class TuningChimeItem extends Item {
    private static final int COOLDOWN_TICKS = 100;
    private static final double BANISH_RADIUS = 14.0;

    public TuningChimeItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult use(Level level, Player user, InteractionHand hand) {
        ItemStack stack = user.getItemInHand(hand);

        if (!level.isClientSide() && level instanceof ServerLevel serverLevel && user instanceof ServerPlayer serverPlayer) {
            float resonance = ResonanceManager.getResonance(serverPlayer);
            float pitch = 1.08f - (resonance / 100.0f) * 0.34f;

            serverLevel.playSound(
                    null,
                    user.getX(),
                    user.getY() + 1.0,
                    user.getZ(),
                    ModSounds.CHIME_PULSE,
                    SoundSource.PLAYERS,
                    1.0f,
                    pitch
            );

            int points = 20;
            for (int i = 0; i < points; i++) {
                double angle = (Math.PI * 2.0 * i) / points;
                double rx = Math.cos(angle) * 1.8;
                double rz = Math.sin(angle) * 1.8;
                serverLevel.sendParticles(
                        ParticleTypes.SOUL_FIRE_FLAME,
                        user.getX() + rx,
                        user.getY() + 1.05,
                        user.getZ() + rz,
                        1, 0.0, 0.02, 0.0, 0.01
                );
            }

            AABB area = user.getBoundingBox().inflate(BANISH_RADIUS);
            List<ChimeWraithEntity> wraiths = serverLevel.getEntitiesOfClass(ChimeWraithEntity.class, area, e -> true);
            int banished = 0;
            for (ChimeWraithEntity wraith : wraiths) {
                wraith.banishWithChime();
                banished++;
            }

            if (banished > 0) {
                ResonanceManager.addResonance(serverPlayer, -35.0f);
                serverPlayer.sendOverlayMessage(
                        Component.literal("The echo shatters in the clear ring.").withStyle(ChatFormatting.AQUA, ChatFormatting.ITALIC)
                );
            } else {
                ResonanceManager.addResonance(serverPlayer, -14.0f);
                String hint;
                ChatFormatting color;
                if (resonance < 25f) {
                    hint = "The air is still... for now.";
                    color = ChatFormatting.GRAY;
                } else if (resonance < 50f) {
                    hint = "The chime hums unevenly behind you.";
                    color = ChatFormatting.AQUA;
                } else if (resonance < 75f) {
                    hint = "Something nearby vibrates in answer.";
                    color = ChatFormatting.LIGHT_PURPLE;
                } else {
                    hint = "The chime shudders violently in your hand!";
                    color = ChatFormatting.RED;
                }
                serverPlayer.sendOverlayMessage(Component.literal(hint).withStyle(color, ChatFormatting.ITALIC));
            }

            user.getCooldowns().addCooldown(stack, COOLDOWN_TICKS);
            stack.hurtAndBreak(1, user, hand);
        }

        return InteractionResult.SUCCESS;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display,
                                Consumer<Component> tooltip, TooltipFlag flag) {
        tooltip.accept(Component.translatable("tooltip.hollowchime.tuning_chime").withStyle(ChatFormatting.GRAY, ChatFormatting.ITALIC));
    }
}
