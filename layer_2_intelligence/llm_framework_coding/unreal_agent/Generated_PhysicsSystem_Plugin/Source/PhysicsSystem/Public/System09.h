#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System09.generated.h"

UCLASS(BlueprintType)
class PHYSICSSYSTEM_API USystem09 : public UObject
{
    GENERATED_BODY()

public:
    USystem09();
    
    UFUNCTION(BlueprintCallable, Category = "PhysicsSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "PhysicsSystem")
    void Tick(float DeltaTime);
};
