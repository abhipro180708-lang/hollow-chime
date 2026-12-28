package dev.echocompass.block;

import dev.echocompass.data.EchoState;
import dev.echocompass.registry.ModSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

public class AnchorChimeBlock extends Block {
    public AnchorChimeBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide() && level instanceof ServerLevel serverLevel && player instanceof ServerPlayer sp) {
            EchoState echo = EchoState.get(serverLevel.getServer());
            String dim = serverLevel.dimension().identifier().toString();
            echo.setHome(sp.getUUID(), pos, dim);
            echo.setMode(sp.getUUID(), EchoState.Mode.HOME);

            serverLevel.playSound(null, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5,
                    ModSounds.ANCHOR_BIND, SoundSource.BLOCKS, 1.0f, 1.0f);
            serverLevel.sendParticles(ParticleTypes.SOUL_FIRE_FLAME,
                    pos.getX() + 0.5, pos.getY() + 1.05, pos.getZ() + 0.5, 16, 0.35, 0.25, 0.35, 0.02);

            sp.sendOverlayMessage(
                    Component.literal(String.format("Home Anchor locked at %d, %d, %d", pos.getX(), pos.getY(), pos.getZ()))
                            .withStyle(ChatFormatting.GREEN, ChatFormatting.BOLD)
            );
        }
        return InteractionResult.SUCCESS;
    }
}
