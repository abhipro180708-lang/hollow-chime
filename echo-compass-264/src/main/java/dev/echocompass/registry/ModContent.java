package dev.echocompass.registry;

import dev.echocompass.EchoCompassMod;
import dev.echocompass.block.AnchorChimeBlock;
import dev.echocompass.item.EchoCompassItem;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;

public final class ModContent {
    public static final ResourceKey<Block> ANCHOR_BLOCK_KEY = ResourceKey.create(Registries.BLOCK, EchoCompassMod.id("anchor_chime"));
    public static final ResourceKey<Item> ANCHOR_ITEM_KEY = ResourceKey.create(Registries.ITEM, EchoCompassMod.id("anchor_chime"));
    public static final ResourceKey<Item> COMPASS_ITEM_KEY = ResourceKey.create(Registries.ITEM, EchoCompassMod.id("echo_compass"));
    public static final ResourceKey<CreativeModeTab> TAB_KEY = ResourceKey.create(Registries.CREATIVE_MODE_TAB, EchoCompassMod.id("main"));

    public static final Block ANCHOR_CHIME = registerBlock(
            ANCHOR_BLOCK_KEY,
            ANCHOR_ITEM_KEY,
            new AnchorChimeBlock(BlockBehaviour.Properties.of()
                    .setId(ANCHOR_BLOCK_KEY)
                    .mapColor(MapColor.COLOR_CYAN)
                    .strength(3.0f, 6.0f)
                    .requiresCorrectToolForDrops()
                    .sound(BlockSoundSets.AMETHYST_BLOCK)
                    .lightLevel(state -> 7))
    );

    public static final Item ECHO_COMPASS = Registry.register(
            BuiltInRegistries.ITEM,
            COMPASS_ITEM_KEY,
            new EchoCompassItem(new Item.Properties().setId(COMPASS_ITEM_KEY).stacksTo(1))
    );

    public static final CreativeModeTab ECHO_COMPASS_TAB = Registry.register(
            BuiltInRegistries.CREATIVE_MODE_TAB,
            TAB_KEY,
            FabricCreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.echocompass.main"))
                    .icon(() -> new ItemStack(ECHO_COMPASS))
                    .displayItems((params, output) -> {
                        output.accept(ECHO_COMPASS);
                        output.accept(ANCHOR_CHIME);
                    })
                    .build()
    );

    private ModContent() {}

    private static Block registerBlock(ResourceKey<Block> blockKey, ResourceKey<Item> itemKey, Block block) {
        Block registered = Registry.register(BuiltInRegistries.BLOCK, blockKey, block);
        Registry.register(BuiltInRegistries.ITEM, itemKey,
                new BlockItem(registered, new Item.Properties().setId(itemKey).useBlockDescriptionPrefix()));
        return registered;
    }

    public static void init() {}
}
