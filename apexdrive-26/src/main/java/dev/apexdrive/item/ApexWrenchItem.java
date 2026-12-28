package dev.apexdrive.item;

import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.TooltipDisplay;

import java.util.function.Consumer;

public class ApexWrenchItem extends Item {
    public ApexWrenchItem(Properties properties) {
        super(properties);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, TooltipDisplay display,
                                Consumer<Component> tooltip, TooltipFlag flag) {
        tooltip.accept(Component.translatable("item.apexdrive.apex_wrench.tooltip").withStyle(ChatFormatting.GOLD));
        tooltip.accept(Component.literal("§7• Right-click: Inspect & repair (+15 HP)").withStyle(ChatFormatting.GRAY));
        tooltip.accept(Component.literal("§7• Shift + Right-click: Revert back to mob").withStyle(ChatFormatting.GRAY));
    }
}
