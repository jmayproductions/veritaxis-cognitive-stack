// Targeting System

#pragma once

#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "TargetingSystem.generated.h"

UCLASS()
class GAMEPLAYABILITYSYSTEM_API UTargetingSystem : public UObject
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintCallable, Category = "Targeting")
    TArray<AActor*> FindTargetsInRadius(FVector Location, float Radius);
};
