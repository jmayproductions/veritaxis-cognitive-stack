#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System03.generated.h"

UCLASS(BlueprintType)
class PHYSICSSYSTEM_API USystem03 : public UObject
{
    GENERATED_BODY()

public:
    USystem03();
    
    UFUNCTION(BlueprintCallable, Category = "PhysicsSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "PhysicsSystem")
    void Tick(float DeltaTime);
};
