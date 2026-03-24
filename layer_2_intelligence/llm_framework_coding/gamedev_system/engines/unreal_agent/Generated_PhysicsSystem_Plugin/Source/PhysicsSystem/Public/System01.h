#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System01.generated.h"

UCLASS(BlueprintType)
class PHYSICSSYSTEM_API USystem01 : public UObject
{
    GENERATED_BODY()

public:
    USystem01();
    
    UFUNCTION(BlueprintCallable, Category = "PhysicsSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "PhysicsSystem")
    void Tick(float DeltaTime);
};
