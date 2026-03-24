// Extended Gameplay Effect Context

#pragma once

#include "CoreMinimal.h"
#include "GameplayEffectTypes.h"
#include "ExtendedGameplayEffectContext.generated.h"

/**
 * Extended effect context with additional data
 */
USTRUCT()
struct GAMEPLAYABILITYSYSTEM_API FExtendedGameplayEffectContext : public FGameplayEffectContext
{
    GENERATED_BODY()

public:
    // Critical hit data
    UPROPERTY()
    bool bIsCriticalHit;

    UPROPERTY()
    float CriticalHitMultiplier;

    // Damage type
    UPROPERTY()
    FGameplayTag DamageType;

    // Source weapon/ability
    UPROPERTY()
    TWeakObjectPtr<UObject> SourceObject;

    virtual UScriptStruct* GetScriptStruct() const override
    {
        return FExtendedGameplayEffectContext::StaticStruct();
    }

    virtual FExtendedGameplayEffectContext* Duplicate() const override
    {
        FExtendedGameplayEffectContext* NewContext = new FExtendedGameplayEffectContext();
        *NewContext = *this;
        NewContext->AddActors(Actors);
        if (GetHitResult())
        {
            NewContext->AddHitResult(*GetHitResult(), true);
        }
        return NewContext;
    }

    virtual bool NetSerialize(FArchive& Ar, class UPackageMap* Map, bool& bOutSuccess) override;
};

template<>
struct TStructOpsTypeTraits<FExtendedGameplayEffectContext> : public TStructOpsTypeTraitsBase2<FExtendedGameplayEffectContext>
{
    enum
    {
        WithNetSerializer = true,
        WithCopy = true
    };
};
