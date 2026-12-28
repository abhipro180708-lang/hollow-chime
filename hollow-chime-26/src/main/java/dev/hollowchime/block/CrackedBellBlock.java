package dev.hollowchime.block;

import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

public class CrackedBellBlock extends Block {
    public CrackedBellBlock(Properties properties) {
        super(properties);
    }

    @Override
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide() && level instanceof ServerLevel serverLevel) {
            serverLevel.playSound(
                    null,
                    pos.getX() + 0.5,
                    pos.getY() + 0.5,
                    pos.getZ() + 0.5,
                    ModSounds.CRACKED_BELL_RING,
                    SoundSource.BLOCKS,
                    1.35f,
                    0.82f + serverLevel.getRandom().nextFloat() * 0.14f
            );

            serverLevel.sendParticles(
                    ParticleTypes.SOUL_FIRE_FLAME,
                    pos.getX() + 0.5,
                    pos.getY() + 0.85,
                    pos.getZ() + 0.5,
                    18, 0.45, 0.35, 0.45, 0.02
            );
            serverLevel.sendParticles(
                    ParticleTypes.ASH,
                    pos.getX() + 0.5,
                    pos.getY() + 0.65,
                    pos.getZ() + 0.5,
                    28, 0.6, 0.4, 0.6, 0.04
            );

            if (player instanceof ServerPlayer serverPlayer) {
                ResonanceManager.onCrackedBellRung(serverPlayer, pos);
            }
        }
        return InteractionResult.SUCCESS;
    }
}
