// Extended Gameplay Effect Context Implementation

#include "ExtendedGameplayEffectContext.h"

bool FExtendedGameplayEffectContext::NetSerialize(FArchive& Ar, UPackageMap* Map, bool& bOutSuccess)
{
    FGameplayEffectContext::NetSerialize(Ar, Map, bOutSuccess);

    Ar << bIsCriticalHit;
    Ar << CriticalHitMultiplier;
    Ar << DamageType;

    // Serialize source object
    Ar << SourceObject;

    bOutSuccess = true;
    return true;
}
