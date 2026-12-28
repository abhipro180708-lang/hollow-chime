package dev.echocompass.item;

import dev.echocompass.data.EchoState;
import dev.echocompass.logic.EchoLogic;
import dev.echocompass.registry.ModSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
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
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BedBlock;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

import java.util.function.Consumer;

public class EchoCompassItem extends Item {
    private static final int PING_COOLDOWN_TICKS = 24;

    public EchoCompassItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        Player player = context.getPlayer();
        if (player == null || !player.isShiftKeyDown()) {
            return InteractionResult.PASS;
        }
        BlockPos pos = context.getClickedPos();
        BlockState state = level.getBlockState(pos);
        boolean bindable = state.getBlock() instanceof BedBlock
                || state.is(Blocks.CAMPFIRE)
                || state.is(Blocks.SOUL_CAMPFIRE)
                || state.is(Blocks.LODESTONE);

        if (!bindable) {
            return InteractionResult.PASS;
        }
        if (!level.isClientSide() && level instanceof ServerLevel serverLevel && player instanceof ServerPlayer sp) {
            EchoState echo = EchoState.get(serverLevel.getServer());
            echo.setHome(sp.getUUID(), pos, serverLevel.dimension().identifier().toString());
            echo.setMode(sp.getUUID(), EchoState.Mode.HOME);

            serverLevel.playSound(null, pos.getX() + 0.5, pos.getY() + 0.7, pos.getZ() + 0.5,
                    ModSounds.ANCHOR_BIND, SoundSource.PLAYERS, 1.0f, 1.0f);
            serverLevel.sendParticles(ParticleTypes.HAPPY_VILLAGER,
                    pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5, 12, 0.35, 0.25, 0.35, 0.02);
            sp.sendOverlayMessage(
                    Component.literal(String.format("Home Anchor set at %d, %d, %d", pos.getX(), pos.getY(), pos.getZ()))
                            .withStyle(ChatFormatting.GREEN, ChatFormatting.BOLD)
            );
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public InteractionResult use(Level level, Player user, InteractionHand hand) {
        ItemStack stack = user.getItemInHand(hand);
        if (!level.isClientSide() && level instanceof ServerLevel serverLevel && user instanceof ServerPlayer sp) {
            if (sp.isShiftKeyDown()) {
                EchoState.Mode next = EchoState.get(serverLevel.getServer()).cycleMode(sp.getUUID());
                serverLevel.playSound(null, sp.getX(), sp.getY() + 1.0, sp.getZ(),
                        ModSounds.MODE_SWITCH, SoundSource.PLAYERS, 0.9f, 1.0f);
                ChatFormatting color = switch (next) {
                    case DEATH -> ChatFormatting.AQUA;
                    case SPAWNER -> ChatFormatting.LIGHT_PURPLE;
                    case HOME -> ChatFormatting.GREEN;
                };
                sp.sendOverlayMessage(Component.literal("Mode: " + next.displayName).withStyle(color, ChatFormatting.BOLD));
            } else {
                EchoLogic.ping(sp);
                sp.getCooldowns().addCooldown(stack, PING_COOLDOWN_TICKS);
            }
        }
        return InteractionResult.SUCCESS;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display,
                                Consumer<Component> tooltip, TooltipFlag flag) {
        tooltip.accept(Component.translatable("tooltip.echocompass.echo_compass").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.translatable("tooltip.echocompass.echo_compass_modes").withStyle(ChatFormatting.DARK_AQUA, ChatFormatting.ITALIC));
    }
}
