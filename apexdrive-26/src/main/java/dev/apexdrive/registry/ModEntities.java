package dev.apexdrive.registry;

import dev.apexdrive.ApexDrive;
import dev.apexdrive.entity.ApexProjectileEntity;
import dev.apexdrive.entity.ApexVehicleEntity;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;

public final class ModEntities {
    public static final ResourceKey<EntityType<?>> VEHICLE_KEY =
            ResourceKey.create(Registries.ENTITY_TYPE, Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "vehicle"));
    public static final ResourceKey<EntityType<?>> MISSILE_KEY =
            ResourceKey.create(Registries.ENTITY_TYPE, Identifier.fromNamespaceAndPath(ApexDrive.MOD_ID, "missile"));

    public static final EntityType<ApexVehicleEntity> VEHICLE = Registry.register(
            BuiltInRegistries.ENTITY_TYPE,
            VEHICLE_KEY,
            EntityType.Builder.of(ApexVehicleEntity::new, MobCategory.MISC)
                    .sized(1.4f, 1.05f)
                    .clientTrackingRange(10)
                    .updateInterval(2)
                    .build(VEHICLE_KEY)
    );

    public static final EntityType<ApexProjectileEntity> MISSILE = Registry.register(
            BuiltInRegistries.ENTITY_TYPE,
            MISSILE_KEY,
            EntityType.Builder.of(ApexProjectileEntity::new, MobCategory.MISC)
                    .sized(0.45f, 0.45f)
                    .clientTrackingRange(10)
                    .updateInterval(1)
                    .build(MISSILE_KEY)
    );

    private ModEntities() {
    }

    public static void register() {
        FabricDefaultAttributeRegistry.register(VEHICLE, ApexVehicleEntity.createVehicleAttributes());
    }
}
