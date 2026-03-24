// Copyright 2026. All Rights Reserved.

#include "ObjectPoolSubsystem.h"
#include "Engine/World.h"

void UObjectPoolSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    UE_LOG(LogTemp, Log, TEXT("ObjectPoolSubsystem Initialized"));
}

void UObjectPoolSubsystem::Deinitialize()
{
    ClearAllPools();
    Super::Deinitialize();
}

void UObjectPoolSubsystem::CreatePool(TSubclassOf<AActor> ActorClass, int32 PoolSize)
{
    if (!ActorClass)
    {
        return;
    }
    
    if (!Pools.Contains(ActorClass))
    {
        Pools.Add(ActorClass, FActorPool());
    }
    
    ExpandPool(ActorClass, PoolSize);
    
    UE_LOG(LogTemp, Log, TEXT("Pool created for %s with %d actors"), *ActorClass->GetName(), PoolSize);
}

AActor* UObjectPoolSubsystem::Acquire(TSubclassOf<AActor> ActorClass, FVector Location, FRotator Rotation)
{
    if (!ActorClass)
    {
        return nullptr;
    }
    
    if (!Pools.Contains(ActorClass))
    {
        CreatePool(ActorClass, 10);
    }
    
    FActorPool& Pool = Pools[ActorClass];
    
    if (Pool.Available.Num() == 0)
    {
        ExpandPool(ActorClass, 5);
    }
    
    AActor* Actor = Pool.Available.Pop();
    Actor->SetActorLocationAndRotation(Location, Rotation);
    Actor->SetActorHiddenInGame(false);
    Actor->SetActorEnableCollision(true);
    Pool.InUse.Add(Actor);
    
    return Actor;
}

void UObjectPoolSubsystem::Release(AActor* Actor)
{
    if (!Actor)
    {
        return;
    }
    
    TSubclassOf<AActor> ActorClass = Actor->GetClass();
    if (!Pools.Contains(ActorClass))
    {
        return;
    }
    
    FActorPool& Pool = Pools[ActorClass];
    
    Pool.InUse.Remove(Actor);
    Actor->SetActorHiddenInGame(true);
    Actor->SetActorEnableCollision(false);
    Pool.Available.Add(Actor);
}

void UObjectPoolSubsystem::ClearPool(TSubclassOf<AActor> ActorClass)
{
    if (!Pools.Contains(ActorClass))
    {
        return;
    }
    
    FActorPool& Pool = Pools[ActorClass];
    
    for (AActor* Actor : Pool.Available)
    {
        if (Actor)
        {
            Actor->Destroy();
        }
    }
    
    for (AActor* Actor : Pool.InUse)
    {
        if (Actor)
        {
            Actor->Destroy();
        }
    }
    
    Pools.Remove(ActorClass);
}

void UObjectPoolSubsystem::ClearAllPools()
{
    for (auto& Pair : Pools)
    {
        ClearPool(Pair.Key);
    }
    Pools.Empty();
}

void UObjectPoolSubsystem::ExpandPool(TSubclassOf<AActor> ActorClass, int32 Count)
{
    if (!ActorClass || !Pools.Contains(ActorClass))
    {
        return;
    }
    
    FActorPool& Pool = Pools[ActorClass];
    UWorld* World = GetWorld();
    
    for (int32 i = 0; i < Count; ++i)
    {
        AActor* NewActor = World->SpawnActor<AActor>(ActorClass);
        if (NewActor)
        {
            NewActor->SetActorHiddenInGame(true);
            NewActor->SetActorEnableCollision(false);
            Pool.Available.Add(NewActor);
        }
    }
}