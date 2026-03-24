// Copyright 2026. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "GameplayTagContainer.h"
#include "GameplayTagManager.generated.h"

/**
 * Enhanced gameplay tag utilities
 */
UCLASS()
class COREINFRASTRUCTURE_API UGameplayTagManager : public UGameInstanceSubsystem
{
    GENERATED_BODY()
    
public:
    // Tag validation and utilities
    UFUNCTION(BlueprintPure, Category = "Gameplay Tags")
    bool IsTagValid(FGameplayTag Tag) const;
};