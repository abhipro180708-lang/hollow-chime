package dev.hollowchime.block;

import dev.hollowchime.horror.ResonanceManager;
import dev.hollowchime.registry.ModSounds;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

import java.util.List;

/**
 * Decorative cursed bronze bell block. Right-clicking it emits a cracked,
 * dissonant toll that surges nearby Resonance and can summon the Bell Wraith early.
 */
public class CrackedBellBlock extends Block {
    public CrackedBellBlock(Settings settings) {
        super(settings);
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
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

            serverWorld.spawnParticles(
                    ParticleTypes.SOUL_FIRE_FLAME,
                    pos.getX() + 0.5,
                    pos.getY() + 0.85,
                    pos.getZ() + 0.5,
                    18,
                    0.45,
                    0.35,
                    0.45,
                    0.02
            );
            serverWorld.spawnParticles(
                    ParticleTypes.ASH,
                    pos.getX() + 0.5,
                    pos.getY() + 0.65,
                    pos.getZ() + 0.5,
                    28,
                    0.6,
                    0.4,
                    0.6,
                    0.04
            );

            if (player instanceof ServerPlayerEntity serverPlayer) {
                ResonanceManager.onCrackedBellRung(serverPlayer, pos);
            }
        }
        return ActionResult.SUCCESS;
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        tooltip.add(Text.translatable("tooltip.hollowchime.cracked_bell").formatted(Formatting.DARK_AQUA, Formatting.ITALIC));
    }
}
