package dev.hollowchime.block;

import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.client.item.TooltipContext;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.BlockView;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

import java.util.List;

public class CrackedBellBlock extends Block {
    public CrackedBellBlock(Settings settings) {
        super(settings);
    }

    @Override
    public ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (!world.isClient && world instanceof ServerWorld serverWorld) {
            serverWorld.playSound(
                    null,
                    pos.getX() + 0.5,
                    pos.getY() + 0.5,
                    pos.getZ() + 0.5,
                    ModSounds.CRACKED_BELL_RING,
                    SoundCategory.BLOCKS,
                    1.35f,
                    0.82f + serverWorld.random.nextFloat() * 0.14f
            );
            serverWorld.spawnParticles(ParticleTypes.SOUL_FIRE_FLAME, pos.getX() + 0.5, pos.getY() + 0.85, pos.getZ() + 0.5, 18, 0.45, 0.35, 0.45, 0.02);
            serverWorld.spawnParticles(ParticleTypes.ASH, pos.getX() + 0.5, pos.getY() + 0.65, pos.getZ() + 0.5, 28, 0.6, 0.4, 0.6, 0.04);

            if (player instanceof ServerPlayerEntity serverPlayer) {
                ResonanceManager.onCrackedBellRung(serverPlayer, pos);
            }
        }
        return ActionResult.SUCCESS;
    }

    @Override
    public void appendTooltip(ItemStack stack, @Nullable BlockView world, List<Text> tooltip, TooltipContext options) {
        tooltip.add(Text.translatable("tooltip.hollowchime.cracked_bell").formatted(Formatting.DARK_AQUA, Formatting.ITALIC));
    }
}
