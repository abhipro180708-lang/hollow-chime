package dev.apexvein;

import com.mojang.brigadier.arguments.StringArgumentType;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

/**
 * ApexVein v1.0.0 — Zero-Mixin Ripple Vein Miner & Instant Tree Chopper.
 * Features:
 *  - 26-neighbor connected vein BFS (merges stone + deepslate ore variants!)
 *  - Ripple cascade animation (2 ores/tick, 3 logs/tick) with escalating chime audio & sparks
 *  - Auto-pickup straight into inventory (safe over lava/ravines!)
 *  - Instant tree felling + automatic matching sapling replant
 *  - Native Fortune / Silk Touch drops via Block.getDrops(...)
 *  - Smart tool durability guard (pauses at <= 2 durability remaining)
 *  - /apexvein command & V-key mode cycle (SNEAK / ALWAYS / OFF)
 */
public class ApexVeinMod implements ModInitializer {
    public static final int MAX_ORE_VEIN = 64;
    public static final int MAX_TREE_LOGS = 96;
    private static final int ORES_PER_TICK = 2;
    private static final int LOGS_PER_TICK = 3;
    private static final int MIN_DURABILITY_GUARD = 2;

    public enum Mode {
        SNEAK("§aSNEAK"),
        ALWAYS("§bALWAYS"),
        OFF("§cOFF");

        public final String label;
        Mode(String label) { this.label = label; }
        public Mode next() {
            Mode[] v = values();
            return v[(ordinal() + 1) % v.length];
        }
    }

    private enum Family {
        COAL("Coal Vein", 1, false, null),
        IRON("Iron Vein", 0, false, null),
        COPPER("Copper Vein", 0, false, null),
        GOLD("Gold Vein", 0, false, null),
        REDSTONE("Redstone Vein", 3, false, null),
        LAPIS("Lapis Vein", 3, false, null),
        EMERALD("Emerald Vein", 5, false, null),
        DIAMOND("Diamond Vein", 5, false, null),
        QUARTZ("Quartz Vein", 3, false, null),
        NETHER_GOLD("Nether Gold Vein", 1, false, null),
        ANCIENT_DEBRIS("Ancient Debris", 0, false, null),
        OAK("Oak Tree", 0, true, Items.OAK_SAPLING),
        SPRUCE("Spruce Tree", 0, true, Items.SPRUCE_SAPLING),
        BIRCH("Birch Tree", 0, true, Items.BIRCH_SAPLING),
        JUNGLE("Jungle Tree", 0, true, Items.JUNGLE_SAPLING),
        ACACIA("Acacia Tree", 0, true, Items.ACACIA_SAPLING),
        DARK_OAK("Dark Oak Tree", 0, true, Items.DARK_OAK_SAPLING),
        MANGROVE("Mangrove Tree", 0, true, Items.MANGROVE_PROPAGULE),
        CHERRY("Cherry Tree", 0, true, Items.CHERRY_SAPLING),
        PALE_OAK("Pale Oak Tree", 0, true, Items.PALE_OAK_SAPLING),
        CRIMSON("Crimson Stem", 0, true, Items.CRIMSON_FUNGUS),
        WARPED("Warped Stem", 0, true, Items.WARPED_FUNGUS);

        final String displayName;
        final int xpPerBlock;
        final boolean isTree;
        final Item saplingItem;

        Family(String displayName, int xpPerBlock, boolean isTree, Item saplingItem) {
            this.displayName = displayName;
            this.xpPerBlock = xpPerBlock;
            this.isTree = isTree;
            this.saplingItem = saplingItem;
        }
    }

    private static final class CascadeJob {
        final UUID playerId;
        final ServerLevel level;
        final Family family;
        final Deque<BlockPos> queue;
        final BlockPos origin;
        int minedCount = 1; // Origin block already broken by player
        boolean replanted = false;

        CascadeJob(UUID playerId, ServerLevel level, Family family, Deque<BlockPos> queue, BlockPos origin) {
            this.playerId = playerId;
            this.level = level;
            this.family = family;
            this.queue = queue;
            this.origin = origin;
        }
    }

    private static final Map<UUID, Mode> PLAYER_MODES = new ConcurrentHashMap<>();
    private static final List<CascadeJob> ACTIVE_JOBS = new ArrayList<>();
    private static final Set<BlockPos> SCHEDULED_POS = new HashSet<>();

    @Override
    public void onInitialize() {
        registerCommands();
        registerBreakHook();
        ServerTickEvents.END_SERVER_TICK.register(ApexVeinMod::tickJobs);
    }

    private static Mode getMode(UUID id) {
        return PLAYER_MODES.getOrDefault(id, Mode.SNEAK);
    }

    private static void registerCommands() {
        CommandRegistrationCallback.EVENT.register((dispatcher, registryAccess, environment) ->
            dispatcher.register(Commands.literal("apexvein")
                .executes(ctx -> {
                    ServerPlayer sp = ctx.getSource().getPlayer();
                    if (sp == null) return 0;
                    Mode m = getMode(sp.getUUID());
                    sp.displayClientMessage(Component.literal(
                            "§b§lApexVein §8» Mode: " + m.label + " §7(Press V or /apexvein toggle)"
                    ), true);
                    return 1;
                })
                .then(Commands.literal("toggle").executes(ctx -> {
                    ServerPlayer sp = ctx.getSource().getPlayer();
                    if (sp == null) return 0;
                    Mode next = getMode(sp.getUUID()).next();
                    PLAYER_MODES.put(sp.getUUID(), next);
                    sp.displayClientMessage(Component.literal(
                            "§b§lApexVein §8» Mode: " + next.label +
                                    (next == Mode.SNEAK ? " §7(Hold Shift)" : "")
                    ), true);
                    return 1;
                }))
                .then(Commands.literal("mode")
                    .then(Commands.argument("value", StringArgumentType.word()).executes(ctx -> {
                        ServerPlayer sp = ctx.getSource().getPlayer();
                        if (sp == null) return 0;
                        String raw = StringArgumentType.getString(ctx, "value").toUpperCase(Locale.ROOT);
                        Mode next;
                        try {
                            next = Mode.valueOf(raw);
                        } catch (IllegalArgumentException e) {
                            sp.displayClientMessage(Component.literal("§cUse: sneak | always | off"), true);
                            return 0;
                        }
                        PLAYER_MODES.put(sp.getUUID(), next);
                        sp.displayClientMessage(Component.literal("§b§lApexVein §8» Mode: " + next.label), true);
                        return 1;
                    }))
                )
            )
        );
    }

    private static void registerBreakHook() {
        PlayerBlockBreakEvents.AFTER.register((world, player, pos, state, blockEntity) -> {
            if (!(world instanceof ServerLevel serverLevel)) return;
            if (!(player instanceof ServerPlayer serverPlayer)) return;
            if (SCHEDULED_POS.contains(pos)) return;

            Mode mode = getMode(serverPlayer.getUUID());
            if (mode == Mode.OFF) return;
            if (mode == Mode.SNEAK && !serverPlayer.isShiftKeyDown()) return;

            Family family = classify(state);
            if (family == null) return;

            ItemStack tool = serverPlayer.getMainHandItem();
            if (family.isTree) {
                if (!tool.is(ItemTags.AXES) && !serverPlayer.isCreative()) return;
            } else {
                if (!tool.is(ItemTags.PICKAXES) && !serverPlayer.isCreative()) return;
            }

            // Re-plant sapling if a tree base sits on soil
            boolean replanted = false;
            if (family.isTree && serverPlayer.isAlive()) {
                replanted = tryReplantSapling(serverLevel, serverPlayer, pos, family);
            }

            int maxCount = family.isTree ? MAX_TREE_LOGS : MAX_ORE_VEIN;
            Deque<BlockPos> vein = collectConnected(serverLevel, pos, family, maxCount);
            if (vein.isEmpty()) {
                if (replanted) {
                    serverPlayer.displayClientMessage(Component.literal(
                            "§b§lApexVein §8» §aSapling Replanted!"
                    ), true);
                }
                return;
            }

            CascadeJob job = new CascadeJob(serverPlayer.getUUID(), serverLevel, family, vein, pos.immutable());
            job.replanted = replanted;
            ACTIVE_JOBS.add(job);
            SCHEDULED_POS.addAll(vein);
        });
    }

    private static void tickJobs(MinecraftServer server) {
        if (ACTIVE_JOBS.isEmpty()) return;

        Iterator<CascadeJob> it = ACTIVE_JOBS.iterator();
        while (it.hasNext()) {
            CascadeJob job = it.next();
            ServerPlayer player = server.getPlayerList().getPlayer(job.playerId);
            if (player == null || !player.isAlive()) {
                cleanupJob(job);
                it.remove();
                continue;
            }

            ItemStack tool = player.getMainHandItem();
            int perTick = job.family.isTree ? LOGS_PER_TICK : ORES_PER_TICK;

            boolean pausedForDurability = false;
            for (int i = 0; i < perTick && !job.queue.isEmpty(); i++) {
                BlockPos target = job.queue.pollFirst();
                SCHEDULED_POS.remove(target);

                if (!player.isCreative()) {
                    if (tool.isEmpty() || (tool.isDamageableItem() &&
                            (tool.getMaxDamage() - tool.getDamageValue()) <= MIN_DURABILITY_GUARD)) {
                        pausedForDurability = true;
                        break;
                    }
                }

                BlockState st = job.level.getBlockState(target);
                if (classify(st) != job.family) continue;

                // Respect correct tool tier for non-creative ore mining
                if (!player.isCreative() && !job.family.isTree && !player.hasCorrectToolForDrops(st)) {
                    continue;
                }

                BlockEntity be = job.level.getBlockEntity(target);
                List<ItemStack> drops = player.isCreative()
                        ? Collections.emptyList()
                        : Block.getDrops(st, job.level, target, be, player, tool);

                // Break cleanly without spawning duplicate world drops
                job.level.setBlock(target, Blocks.AIR.defaultBlockState(), 3);

                // Auto-pickup drops directly into inventory (safe over lava/void!)
                for (ItemStack drop : drops) {
                    if (drop.isEmpty()) continue;
                    boolean fullyAdded = player.getInventory().add(drop);
                    if (!fullyAdded && !drop.isEmpty()) {
                        ItemEntity overflow = new ItemEntity(
                                job.level, player.getX(), player.getY() + 0.35, player.getZ(), drop
                        );
                        overflow.setNoPickUpDelay();
                        job.level.addFreshEntity(overflow);
                    }
                }

                if (!player.isCreative()) {
                    if (job.family.xpPerBlock > 0 && !hasSilkTouch(tool)) {
                        player.giveExperiencePoints(job.family.xpPerBlock);
                    }
                    if (tool.isDamageableItem()) {
                        tool.hurtAndBreak(1, job.level, player, item -> {});
                    }
                }

                // Visual sparks & rising chime audio (ultra-satisfying Shorts feel!)
                double cx = target.getX() + 0.5;
                double cy = target.getY() + 0.5;
                double cz = target.getZ() + 0.5;
                job.level.sendParticles(
                        job.family.isTree ? ParticleTypes.HAPPY_VILLAGER : ParticleTypes.END_ROD,
                        cx, cy, cz, 4, 0.25, 0.25, 0.25, 0.04
                );
                float pitch = Math.min(2.0f, 0.8f + (job.minedCount * 0.04f));
                job.level.playSound(
                        null, cx, cy, cz,
                        SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS,
                        0.45f, pitch
                );

                job.minedCount++;
            }

            if (pausedForDurability) {
                cleanupJob(job);
                it.remove();
                player.displayClientMessage(Component.literal(
                        "§c§lApexVein Paused §8» §eLow Durability! §7(" + job.minedCount + "x " + job.family.displayName + ")"
                ), true);
                continue;
            }

            String icon = job.family.isTree ? "🪓" : "⛏";
            String bonus = job.replanted ? " §8| §aReplanted" : " §8| §bAuto-Pickup";
            player.displayClientMessage(Component.literal(
                    "§b§lApexVein §8» §a§l" + icon + " " + job.minedCount + "x §f" + job.family.displayName + bonus
            ), true);

            if (job.queue.isEmpty()) {
                player.level().playSound(
                        null, player.getX(), player.getY(), player.getZ(),
                        SoundEvents.EXPERIENCE_ORB_PICKUP, SoundSource.PLAYERS,
                        0.5f, 1.35f
                );
                it.remove();
            }
        }
    }

    private static void cleanupJob(CascadeJob job) {
        while (!job.queue.isEmpty()) {
            SCHEDULED_POS.remove(job.queue.pollFirst());
        }
    }

    private static boolean hasSilkTouch(ItemStack stack) {
        // Lightweight string check avoids RegistryAccess boilerplate across MC versions
        return stack.getEnchantments().toString().toLowerCase(Locale.ROOT).contains("silk_touch");
    }

    private static boolean tryReplantSapling(ServerLevel level, ServerPlayer player, BlockPos basePos, Family family) {
        if (family.saplingItem == null) return false;
        BlockState below = level.getBlockState(basePos.below());
        boolean validSoil = below.is(Blocks.DIRT) || below.is(Blocks.GRASS_BLOCK) ||
                below.is(Blocks.PODZOL) || below.is(Blocks.COARSE_DIRT) ||
                below.is(Blocks.MOSS_BLOCK) || below.is(Blocks.ROOTED_DIRT) ||
                below.is(Blocks.CRIMSON_NYLIUM) || below.is(Blocks.WARPED_NYLIUM);
        if (!validSoil) return false;

        Block saplingBlock = Block.byItem(family.saplingItem);
        if (saplingBlock == Blocks.AIR) return false;

        if (!player.isCreative()) {
            Inventory inv = player.getInventory();
            int slot = -1;
            for (int i = 0; i < inv.getContainerSize(); i++) {
                if (inv.getItem(i).is(family.saplingItem)) {
                    slot = i;
                    break;
                }
            }
            if (slot < 0) return false;
            inv.getItem(slot).shrink(1);
        }

        level.setBlock(basePos, saplingBlock.defaultBlockState(), 3);
        return true;
    }

    private static Deque<BlockPos> collectConnected(ServerLevel level, BlockPos origin, Family family, int maxCount) {
        ArrayDeque<BlockPos> bfs = new ArrayDeque<>();
        Set<BlockPos> visited = new HashSet<>();
        List<BlockPos> found = new ArrayList<>();

        bfs.add(origin);
        visited.add(origin);

        while (!bfs.isEmpty() && found.size() < maxCount) {
            BlockPos cur = bfs.poll();
            int yMin = family.isTree ? 0 : -1;
            for (int dx = -1; dx <= 1; dx++) {
                for (int dy = yMin; dy <= 1; dy++) {
                    for (int dz = -1; dz <= 1; dz++) {
                        if (dx == 0 && dy == 0 && dz == 0) continue;
                        BlockPos next = cur.offset(dx, dy, dz);
                        if (!visited.add(next)) continue;
                        if (SCHEDULED_POS.contains(next)) continue;
                        if (classify(level.getBlockState(next)) == family) {
                            found.add(next.immutable());
                            bfs.add(next.immutable());
                            if (found.size() >= maxCount) break;
                        }
                    }
                    if (found.size() >= maxCount) break;
                }
                if (found.size() >= maxCount) break;
            }
        }

        // Sort nearest-first for crisp wave ripple effect
        found.sort(Comparator.comparingDouble(p -> p.distSqr(origin)));
        return new ArrayDeque<>(found);
    }

    private static Family classify(BlockState state) {
        if (state.is(Blocks.DIAMOND_ORE) || state.is(Blocks.DEEPSLATE_DIAMOND_ORE)) return Family.DIAMOND;
        if (state.is(Blocks.EMERALD_ORE) || state.is(Blocks.DEEPSLATE_EMERALD_ORE)) return Family.EMERALD;
        if (state.is(Blocks.GOLD_ORE) || state.is(Blocks.DEEPSLATE_GOLD_ORE)) return Family.GOLD;
        if (state.is(Blocks.IRON_ORE) || state.is(Blocks.DEEPSLATE_IRON_ORE)) return Family.IRON;
        if (state.is(Blocks.COPPER_ORE) || state.is(Blocks.DEEPSLATE_COPPER_ORE)) return Family.COPPER;
        if (state.is(Blocks.LAPIS_ORE) || state.is(Blocks.DEEPSLATE_LAPIS_ORE)) return Family.LAPIS;
        if (state.is(Blocks.REDSTONE_ORE) || state.is(Blocks.DEEPSLATE_REDSTONE_ORE)) return Family.REDSTONE;
        if (state.is(Blocks.COAL_ORE) || state.is(Blocks.DEEPSLATE_COAL_ORE)) return Family.COAL;
        if (state.is(Blocks.NETHER_QUARTZ_ORE)) return Family.QUARTZ;
        if (state.is(Blocks.NETHER_GOLD_ORE)) return Family.NETHER_GOLD;
        if (state.is(Blocks.ANCIENT_DEBRIS)) return Family.ANCIENT_DEBRIS;

        if (state.is(Blocks.OAK_LOG) || state.is(Blocks.STRIPPED_OAK_LOG) || state.is(Blocks.OAK_WOOD) || state.is(Blocks.STRIPPED_OAK_WOOD)) return Family.OAK;
        if (state.is(Blocks.SPRUCE_LOG) || state.is(Blocks.STRIPPED_SPRUCE_LOG) || state.is(Blocks.SPRUCE_WOOD) || state.is(Blocks.STRIPPED_SPRUCE_WOOD)) return Family.SPRUCE;
        if (state.is(Blocks.BIRCH_LOG) || state.is(Blocks.STRIPPED_BIRCH_LOG) || state.is(Blocks.BIRCH_WOOD) || state.is(Blocks.STRIPPED_BIRCH_WOOD)) return Family.BIRCH;
        if (state.is(Blocks.JUNGLE_LOG) || state.is(Blocks.STRIPPED_JUNGLE_LOG) || state.is(Blocks.JUNGLE_WOOD) || state.is(Blocks.STRIPPED_JUNGLE_WOOD)) return Family.JUNGLE;
        if (state.is(Blocks.ACACIA_LOG) || state.is(Blocks.STRIPPED_ACACIA_LOG) || state.is(Blocks.ACACIA_WOOD) || state.is(Blocks.STRIPPED_ACACIA_WOOD)) return Family.ACACIA;
        if (state.is(Blocks.DARK_OAK_LOG) || state.is(Blocks.STRIPPED_DARK_OAK_LOG) || state.is(Blocks.DARK_OAK_WOOD) || state.is(Blocks.STRIPPED_DARK_OAK_WOOD)) return Family.DARK_OAK;
        if (state.is(Blocks.MANGROVE_LOG) || state.is(Blocks.STRIPPED_MANGROVE_LOG) || state.is(Blocks.MANGROVE_WOOD) || state.is(Blocks.STRIPPED_MANGROVE_WOOD)) return Family.MANGROVE;
        if (state.is(Blocks.CHERRY_LOG) || state.is(Blocks.STRIPPED_CHERRY_LOG) || state.is(Blocks.CHERRY_WOOD) || state.is(Blocks.STRIPPED_CHERRY_WOOD)) return Family.CHERRY;
        if (state.is(Blocks.PALE_OAK_LOG) || state.is(Blocks.STRIPPED_PALE_OAK_LOG) || state.is(Blocks.PALE_OAK_WOOD) || state.is(Blocks.STRIPPED_PALE_OAK_WOOD)) return Family.PALE_OAK;
        if (state.is(Blocks.CRIMSON_STEM) || state.is(Blocks.STRIPPED_CRIMSON_STEM) || state.is(Blocks.CRIMSON_HYPHAE) || state.is(Blocks.STRIPPED_CRIMSON_HYPHAE)) return Family.CRIMSON;
        if (state.is(Blocks.WARPED_STEM) || state.is(Blocks.STRIPPED_WARPED_STEM) || state.is(Blocks.WARPED_HYPHAE) || state.is(Blocks.STRIPPED_WARPED_HYPHAE)) return Family.WARPED;
        return null;
    }
}
