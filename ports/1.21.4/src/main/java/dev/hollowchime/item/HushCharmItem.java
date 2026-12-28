package dev.hollowchime.item;

import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;

import java.util.List;

/**
 * Passive stealth charm. While carried in the player's inventory or offhand,
 * Resonance builds much more slowly and fades faster when crouching in silence.
 */
public class HushCharmItem extends Item {
    public HushCharmItem(Settings settings) {
        super(settings);
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        tooltip.add(Text.translatable("tooltip.hollowchime.hush_charm").formatted(Formatting.GRAY, Formatting.ITALIC));
    }
}
