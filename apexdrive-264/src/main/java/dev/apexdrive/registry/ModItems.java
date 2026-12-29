package dev.apexdrive.registry;

import dev.apexdrive.ApexDrive;
import dev.apexdrive.item.ApexSaddleItem;
import dev.apexdrive.item.ApexWrenchItem;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Rarity;

public final class ModItems {
    public static final ResourceKey<Item> SADDLE_KEY = ResourceKey.create(
            Registries.ITEM, Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "apex_saddle"));
    public static final ResourceKey<Item> WRENCH_KEY = ResourceKey.create(
            Registries.ITEM, Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "apex_wrench"));
    public static final ResourceKey<CreativeModeTab> TAB_KEY = ResourceKey.create(
            Registries.CREATIVE_MODE_TAB, Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "main"));

    public static final Item APEX_SADDLE = Registry.register(
            BuiltInRegistries.ITEM,
            SADDLE_KEY,
            new ApexSaddleItem(new Item.Properties().setId(SADDLE_KEY).stacksTo(16).rarity(Rarity.RARE))
    );

    public static final Item APEX_WRENCH = Registry.register(
            BuiltInRegistries.ITEM,
            WRENCH_KEY,
            new ApexWrenchItem(new Item.Properties().setId(WRENCH_KEY).stacksTo(1).rarity(Rarity.UNCOMMON))
    );

    public static final CreativeModeTab MAIN_TAB = Registry.register(
            BuiltInRegistries.CREATIVE_MODE_TAB,
            TAB_KEY,
            FabricCreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.apexdrive.main"))
                    .icon(() -> new ItemStack(APEX_SADDLE))
                    .displayItems((params, output) -> {
                        output.accept(APEX_SADDLE);
                        output.accept(APEX_WRENCH);
                    })
                    .build()
    );

    private ModItems() {
    }

    public static void register() {
    }
}
