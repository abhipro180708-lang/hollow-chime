package dev.apexdrive.item;

import dev.apexdrive.entity.ApexVehicleEntity;
import dev.apexdrive.entity.VehicleType;
import dev.apexdrive.registry.ModEntities;
import dev.apexdrive.registry.ModSounds;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;

import java.util.function.Consumer;

public class ApexSaddleItem extends Item {
    public ApexSaddleItem(Properties properties) {
        super(properties);
    }

    public static boolean transformMob(ServerLevel level, Player player, InteractionHand hand, LivingEntity mob) {
        if (VehicleType.isBlockedTarget(mob)) {
            return false;
        }
        ApexVehicleEntity vehicle = ModEntities.VEHICLE.create(level, EntitySpawnReason.CONVERSION);
        if (vehicle == null) {
            return false;
        }

        vehicle.captureFromMob(mob);
        mob.discard();
        level.addFreshEntity(vehicle);

        ItemStack stack = player.getItemInHand(hand);
        if (!player.getAbilities().instabuild) {
            stack.shrink(1);
        }

        level.playSound(null, vehicle.getX(), vehicle.getY(), vehicle.getZ(),
                ModSounds.TRANSFORM_IN, SoundSource.NEUTRAL, 1.0f, 1.0f);
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, vehicle.getX(), vehicle.getY() + 0.75, vehicle.getZ(), 28, 0.6, 0.5, 0.6, 0.14);
        level.sendParticles(ParticleTypes.FLAME, vehicle.getX(), vehicle.getY() + 0.5, vehicle.getZ(), 14, 0.45, 0.3, 0.45, 0.05);

        String vName = Component.translatable(vehicle.getVehicleType().translationKey).getString();
        player.sendOverlayMessage(Component.literal("§bApexDrive §8» §aTransformed into §6§l" + vName + "§a!"));
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display,
                                Consumer<Component> tooltip, TooltipFlag flag) {
        tooltip.accept(Component.translatable("item.apexdrive.apex_saddle.tooltip").withStyle(ChatFormatting.AQUA));
        tooltip.accept(Component.literal("§7• Creeper → §2TNT Mortar Truck §8(Cluster)").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.literal("§7• Spider → §8Mech Walker §8(Venom Missiles)").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.literal("§7• Wolf/Fox/Cat → §fTurbo Fang Trike §8(3x Rockets)").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.literal("§7• Slime/Magma → §aBounce Tank §8(Seismic Slam)").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.literal("§7• Skeleton → §fBone Chopper §8(Ballista)").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.literal("§7• Golem/Zombie → §7Heavy Mech §8(Shoulder Rockets)").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.literal("§7• Horse/Pig/Chicken/Squid/Cow/Blaze → §66 Classic Rides!").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.literal("§eRight-Click / V §7while riding: §cFIRE WEAPON!").withStyle(ChatFormatting.YELLOW));
    }
}
