// Copyright 2026. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "ObjectPoolSubsystem.generated.h"

/**
 * Object pooling for performance optimization
 */
UCLASS()
class COREINFRASTRUCTURE_API UObjectPoolSubsystem : public UWorldSubsystem
{
    GENERATED_BODY()
    
public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    virtual void Deinitialize() override;
    
    /**
     * Create pool for actor class
     */
    UFUNCTION(BlueprintCallable, Category = "Object Pool")
    void CreatePool(TSubclassOf<AActor> ActorClass, int32 PoolSize);
    
    /**
     * Acquire actor from pool
     */
    UFUNCTION(BlueprintCallable, Category = "Object Pool")
    AActor* Acquire(TSubclassOf<AActor> ActorClass, FVector Location, FRotator Rotation);
    
    /**
     * Return actor to pool
     */
    UFUNCTION(BlueprintCallable, Category = "Object Pool")
    void Release(AActor* Actor);
    
    /**
     * Clear specific pool
     */
    UFUNCTION(BlueprintCallable, Category = "Object Pool")
    void ClearPool(TSubclassOf<AActor> ActorClass);
    
    /**
     * Clear all pools
     */
    UFUNCTION(BlueprintCallable, Category = "Object Pool")
    void ClearAllPools();
    
private:
    struct FActorPool
    {
        TArray<AActor*> Available;
        TArray<AActor*> InUse;
    };
    
    TMap<TSubclassOf<AActor>, FActorPool> Pools;
    
    void ExpandPool(TSubclassOf<AActor> ActorClass, int32 Count);
};