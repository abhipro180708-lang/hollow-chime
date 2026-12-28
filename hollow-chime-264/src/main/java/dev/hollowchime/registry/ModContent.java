package dev.hollowchime.registry;

import dev.hollowchime.HollowChimeMod;
import dev.hollowchime.block.CrackedBellBlock;
import dev.hollowchime.entity.ChimeWraithEntity;
import dev.hollowchime.item.HushCharmItem;
import dev.hollowchime.item.TuningChimeItem;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.sounds.BlockSoundSets;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;

public final class ModContent {
    public static final ResourceKey<Block> BELL_BLOCK_KEY = ResourceKey.create(Registries.BLOCK, HollowChimeMod.id("cracked_bell"));
    public static final ResourceKey<Item> BELL_ITEM_KEY = ResourceKey.create(Registries.ITEM, HollowChimeMod.id("cracked_bell"));
    public static final ResourceKey<Item> CHIME_ITEM_KEY = ResourceKey.create(Registries.ITEM, HollowChimeMod.id("tuning_chime"));
    public static final ResourceKey<Item> CHARM_ITEM_KEY = ResourceKey.create(Registries.ITEM, HollowChimeMod.id("hush_charm"));
    public static final ResourceKey<EntityType<?>> WRAITH_KEY = ResourceKey.create(Registries.ENTITY_TYPE, HollowChimeMod.id("chime_wraith"));
    public static final ResourceKey<CreativeModeTab> TAB_KEY = ResourceKey.create(Registries.CREATIVE_MODE_TAB, HollowChimeMod.id("main"));

    public static final Block CRACKED_BELL = registerBlock(
            BELL_BLOCK_KEY,
            BELL_ITEM_KEY,
            new CrackedBellBlock(BlockBehaviour.Properties.of()
                    .setId(BELL_BLOCK_KEY)
                    .mapColor(MapColor.COLOR_CYAN)
                    .strength(3.5f, 6.0f)
                    .requiresCorrectToolForDrops()
                    .sound(BlockSoundSets.COPPER)
                    .lightLevel(state -> 4))
    );

    public static final Item TUNING_CHIME = Registry.register(
            BuiltInRegistries.ITEM,
            CHIME_ITEM_KEY,
            new TuningChimeItem(new Item.Properties().setId(CHIME_ITEM_KEY).durability(48))
    );

    public static final Item HUSH_CHARM = Registry.register(
            BuiltInRegistries.ITEM,
            CHARM_ITEM_KEY,
            new HushCharmItem(new Item.Properties().setId(CHARM_ITEM_KEY).stacksTo(1))
    );

    public static final EntityType<ChimeWraithEntity> CHIME_WRAITH = Registry.register(
            BuiltInRegistries.ENTITY_TYPE,
            WRAITH_KEY,
            EntityType.Builder.of(ChimeWraithEntity::new, MobCategory.MONSTER)
                    .sized(0.85f, 2.35f)
                    .clientTrackingRange(64)
                    .build(WRAITH_KEY)
    );

    public static final CreativeModeTab HOLLOW_CHIME_TAB = Registry.register(
            BuiltInRegistries.CREATIVE_MODE_TAB,
            TAB_KEY,
            FabricCreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.hollowchime.main"))
                    .icon(() -> new ItemStack(TUNING_CHIME))
                    .displayItems((params, output) -> {
                        output.accept(TUNING_CHIME);
                        output.accept(HUSH_CHARM);
                        output.accept(CRACKED_BELL);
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

    public static void init() {
        FabricDefaultAttributeRegistry.register(CHIME_WRAITH, ChimeWraithEntity.createAttributes());
    }
}
