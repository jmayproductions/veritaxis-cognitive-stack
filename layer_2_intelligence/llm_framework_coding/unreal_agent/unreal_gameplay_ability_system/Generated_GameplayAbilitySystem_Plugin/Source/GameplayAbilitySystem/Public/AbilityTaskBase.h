// Base Ability Task

#pragma once

#include "CoreMinimal.h"
#include "Abilities/Tasks/AbilityTask.h"
#include "AbilityTaskBase.generated.h"

UCLASS(Abstract)
class GAMEPLAYABILITYSYSTEM_API UAbilityTaskBase : public UAbilityTask
{
    GENERATED_BODY()

public:
    UAbilityTaskBase();
};
