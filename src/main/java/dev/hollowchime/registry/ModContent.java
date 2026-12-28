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
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

public final class ModContent {
    // Block
    public static final Block CRACKED_BELL = registerBlock(
            "cracked_bell",
            new CrackedBellBlock(AbstractBlock.Settings.create()
                    .mapColor(MapColor.DARK_AQUA)
                    .strength(3.5f, 6.0f)
                    .requiresTool()
                    .sounds(BlockSoundGroup.COPPER)
                    .luminance(state -> 4))
    );

    // Items
    public static final Item TUNING_CHIME = registerItem(
            "tuning_chime",
            new TuningChimeItem(new Item.Settings().maxDamage(48))
    );

    public static final Item HUSH_CHARM = registerItem(
            "hush_charm",
            new HushCharmItem(new Item.Settings().maxCount(1))
    );

    // Entity
    public static final EntityType<ChimeWraithEntity> CHIME_WRAITH = Registry.register(
            Registries.ENTITY_TYPE,
            HollowChimeMod.id("chime_wraith"),
            EntityType.Builder.create(ChimeWraithEntity::new, SpawnGroup.MONSTER)
                    .dimensions(0.85f, 2.35f)
                    .maxTrackingRange(64)
                    .build()
    );

    // Creative Tab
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

    private static Item registerItem(String name, Item item) {
        Identifier id = HollowChimeMod.id(name);
        return Registry.register(Registries.ITEM, id, item);
    }

    private static Block registerBlock(String name, Block block) {
        Identifier id = HollowChimeMod.id(name);
        Block registered = Registry.register(Registries.BLOCK, id, block);
        Registry.register(Registries.ITEM, id, new BlockItem(registered, new Item.Settings()));
        return registered;
    }

    public static void init() {
        FabricDefaultAttributeRegistry.register(CHIME_WRAITH, ChimeWraithEntity.createAttributes());
    }
}
