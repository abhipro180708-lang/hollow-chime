package dev.hollowchime.registry;

import dev.hollowchime.HollowChimeMod;
import dev.hollowchime.block.CrackedBellBlock;
import dev.hollowchime.entity.ChimeWraithEntity;
import dev.hollowchime.item.HushCharmItem;
import dev.hollowchime.item.TuningChimeItem;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.block.MapColor;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

public final class ModContent {
    private static final RegistryKey<Block> CRACKED_BELL_KEY = RegistryKey.of(RegistryKeys.BLOCK, HollowChimeMod.id("cracked_bell"));
    private static final RegistryKey<Item> CRACKED_BELL_ITEM_KEY = RegistryKey.of(RegistryKeys.ITEM, HollowChimeMod.id("cracked_bell"));
    private static final RegistryKey<Item> TUNING_CHIME_KEY = RegistryKey.of(RegistryKeys.ITEM, HollowChimeMod.id("tuning_chime"));
    private static final RegistryKey<Item> HUSH_CHARM_KEY = RegistryKey.of(RegistryKeys.ITEM, HollowChimeMod.id("hush_charm"));
    private static final RegistryKey<EntityType<?>> CHIME_WRAITH_KEY = RegistryKey.of(RegistryKeys.ENTITY_TYPE, HollowChimeMod.id("chime_wraith"));

    public static final Block CRACKED_BELL = registerBlock(
            CRACKED_BELL_KEY,
            CRACKED_BELL_ITEM_KEY,
            new CrackedBellBlock(AbstractBlock.Settings.create()
                    .registryKey(CRACKED_BELL_KEY)
                    .mapColor(MapColor.DARK_AQUA)
                    .strength(3.5f, 6.0f)
                    .requiresTool()
                    .sounds(BlockSoundGroup.COPPER)
                    .luminance(state -> 4))
    );

    public static final Item TUNING_CHIME = registerItem(
            TUNING_CHIME_KEY,
            new TuningChimeItem(new Item.Settings().registryKey(TUNING_CHIME_KEY).maxDamage(48))
    );

    public static final Item HUSH_CHARM = registerItem(
            HUSH_CHARM_KEY,
            new HushCharmItem(new Item.Settings().registryKey(HUSH_CHARM_KEY).maxCount(1))
    );

    public static final EntityType<ChimeWraithEntity> CHIME_WRAITH = Registry.register(
            Registries.ENTITY_TYPE,
            CHIME_WRAITH_KEY,
            EntityType.Builder.create(ChimeWraithEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.85f, 2.35f)
                    .maxTrackingRange(64)
                    .build(CHIME_WRAITH_KEY)
    );

    public static final ItemGroup HOLLOW_CHIME_GROUP = Registry.register(
            Registries.ITEM_GROUP,
            HollowChimeMod.id("main"),
            FabricItemGroup.builder()
                    .displayName(Text.translatable("itemGroup.hollowchime.main"))
                    .icon(() -> new ItemStack(TUNING_CHIME))
                    .entries((context, entries) -> {
                        entries.add(TUNING_CHIME);
                        entries.add(HUSH_CHARM);
                        entries.add(CRACKED_BELL);
                    })
                    .build()
    );

    private ModContent() {}

    private static Item registerItem(RegistryKey<Item> key, Item item) {
        return Registry.register(Registries.ITEM, key, item);
    }

    private static Block registerBlock(RegistryKey<Block> blockKey, RegistryKey<Item> itemKey, Block block) {
        Block registered = Registry.register(Registries.BLOCK, blockKey, block);
        Registry.register(Registries.ITEM, itemKey, new BlockItem(registered, new Item.Settings().registryKey(itemKey).useBlockPrefixedTranslationKey()));
        return registered;
    }

    public static void init() {
        FabricDefaultAttributeRegistry.register(CHIME_WRAITH, ChimeWraithEntity.createAttributes());
    }
}
