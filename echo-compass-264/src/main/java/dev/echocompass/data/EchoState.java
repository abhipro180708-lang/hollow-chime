package dev.echocompass.data;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import dev.echocompass.EchoCompassMod;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;

public class EchoState extends SavedData {
    public enum Mode {
        DEATH("Death Echo"),
        SPAWNER("Spawner Sense"),
        HOME("Home Anchor");

        public final String displayName;

        Mode(String displayName) {
            this.displayName = displayName;
        }

        public Mode next() {
            Mode[] vals = values();
            return vals[(this.ordinal() + 1) % vals.length];
        }

        public static Mode byName(String raw) {
            for (Mode m : values()) {
                if (m.name().equalsIgnoreCase(raw)) return m;
            }
            return DEATH;
        }
    }

    public static final class PlayerEntry {
        public Mode mode = Mode.DEATH;
        public BlockPos deathPos;
        public String deathDim;
        public BlockPos homePos;
        public String homeDim;

        public static final Codec<PlayerEntry> CODEC = RecordCodecBuilder.create(inst -> inst.group(
                Codec.STRING.optionalFieldOf("mode", "DEATH").forGetter(e -> e.mode.name()),
                BlockPos.CODEC.optionalFieldOf("deathPos").forGetter(e -> Optional.ofNullable(e.deathPos)),
                Codec.STRING.optionalFieldOf("deathDim").forGetter(e -> Optional.ofNullable(e.deathDim)),
                BlockPos.CODEC.optionalFieldOf("homePos").forGetter(e -> Optional.ofNullable(e.homePos)),
                Codec.STRING.optionalFieldOf("homeDim").forGetter(e -> Optional.ofNullable(e.homeDim))
        ).apply(inst, (modeStr, dp, dd, hp, hd) -> {
            PlayerEntry e = new PlayerEntry();
            e.mode = Mode.byName(modeStr);
            e.deathPos = dp.orElse(null);
            e.deathDim = dd.orElse(null);
            e.homePos = hp.orElse(null);
            e.homeDim = hd.orElse(null);
            return e;
        }));
    }

    private final Map<UUID, PlayerEntry> entries = new HashMap<>();

    public static final Codec<EchoState> CODEC = Codec.unboundedMap(Codec.STRING, PlayerEntry.CODEC)
            .xmap(map -> {
                EchoState state = new EchoState();
                for (Map.Entry<String, PlayerEntry> entry : map.entrySet()) {
                    try {
                        state.entries.put(UUID.fromString(entry.getKey()), entry.getValue());
                    } catch (IllegalArgumentException ignored) {}
                }
                return state;
            }, state -> {
                Map<String, PlayerEntry> out = new HashMap<>();
                for (Map.Entry<UUID, PlayerEntry> entry : state.entries.entrySet()) {
                    out.put(entry.getKey().toString(), entry.getValue());
                }
                return out;
            });

    public static final SavedDataType<EchoState> TYPE = new SavedDataType<>(
            EchoCompassMod.id("echocompass"),
            EchoState::new,
            CODEC,
            null
    );

    public static EchoState get(MinecraftServer server) {
        ServerLevel overworld = server.overworld();
        return overworld.getDataStorage().computeIfAbsent(TYPE);
    }

    public PlayerEntry getOrCreate(UUID uuid) {
        return entries.computeIfAbsent(uuid, id -> new PlayerEntry());
    }

    public void setDeath(UUID uuid, BlockPos pos, String dimId) {
        PlayerEntry e = getOrCreate(uuid);
        e.deathPos = pos.immutable();
        e.deathDim = dimId;
        setDirty();
    }

    public void setHome(UUID uuid, BlockPos pos, String dimId) {
        PlayerEntry e = getOrCreate(uuid);
        e.homePos = pos.immutable();
        e.homeDim = dimId;
        setDirty();
    }

    public Mode cycleMode(UUID uuid) {
        PlayerEntry e = getOrCreate(uuid);
        e.mode = e.mode.next();
        setDirty();
        return e.mode;
    }

    public void setMode(UUID uuid, Mode mode) {
        PlayerEntry e = getOrCreate(uuid);
        e.mode = mode;
        setDirty();
    }
}
