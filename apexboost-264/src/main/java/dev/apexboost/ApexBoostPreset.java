package dev.apexboost;

/**
 * Performance presets for ApexBoost. Each preset defines real CPU/GPU/RAM savings:
 * entity/item/block-entity render distance culling, per-tick particle budget,
 * particle radius cutoff, idle FPS throttle, and vanilla Options targets.
 */
public enum ApexBoostPreset {
    OFF("OFF", "§7OFF", 0, 0, 0, 0, 0, 0, 1.0, true, 2, 0, 5, 10),
    BALANCED("BALANCED", "§aBALANCED", 64, 32, 56, 48, 180, 20, 0.75, true, 1, 1, 2, 6),
    TURBO("TURBO", "§bTURBO", 40, 20, 36, 24, 60, 15, 0.50, false, 0, 2, 1, 4),
    POTATO("POTATO", "§ePOTATO", 26, 14, 22, 14, 20, 10, 0.50, false, 0, 2, 0, 2);

    public final String id;
    public final String label;
    public final double entityCullDistSq;
    public final double itemCullDistSq;
    public final double blockEntityCullDistSq;
    public final double particleCullDistSq;
    public final int maxParticlesPerTick;
    public final int idleFpsLimit;
    public final double entityDistanceScaling;
    public final boolean entityShadows;
    /** 0 = OFF, 1 = FAST, 2 = FANCY */
    public final int cloudLevel;
    /** 0 = ALL, 1 = DECREASED, 2 = MINIMAL */
    public final int particleLevel;
    public final int biomeBlendRadius;
    public final int weatherRadius;

    ApexBoostPreset(
            String id,
            String label,
            int entityCullDist,
            int itemCullDist,
            int blockEntityCullDist,
            int particleCullDist,
            int maxParticlesPerTick,
            int idleFpsLimit,
            double entityDistanceScaling,
            boolean entityShadows,
            int cloudLevel,
            int particleLevel,
            int biomeBlendRadius,
            int weatherRadius
    ) {
        this.id = id;
        this.label = label;
        this.entityCullDistSq = entityCullDist * (double) entityCullDist;
        this.itemCullDistSq = itemCullDist * (double) itemCullDist;
        this.blockEntityCullDistSq = blockEntityCullDist * (double) blockEntityCullDist;
        this.particleCullDistSq = particleCullDist * (double) particleCullDist;
        this.maxParticlesPerTick = maxParticlesPerTick;
        this.idleFpsLimit = idleFpsLimit;
        this.entityDistanceScaling = entityDistanceScaling;
        this.entityShadows = entityShadows;
        this.cloudLevel = cloudLevel;
        this.particleLevel = particleLevel;
        this.biomeBlendRadius = biomeBlendRadius;
        this.weatherRadius = weatherRadius;
    }

    public ApexBoostPreset next() {
        ApexBoostPreset[] values = values();
        return values[(ordinal() + 1) % values.length];
    }

    public static ApexBoostPreset byId(String name) {
        if (name == null) return BALANCED;
        for (ApexBoostPreset p : values()) {
            if (p.id.equalsIgnoreCase(name.trim())) {
                return p;
            }
        }
        return BALANCED;
    }
}
