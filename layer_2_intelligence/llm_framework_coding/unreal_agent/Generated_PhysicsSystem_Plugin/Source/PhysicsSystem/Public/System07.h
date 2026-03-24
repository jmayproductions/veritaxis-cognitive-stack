#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System07.generated.h"

UCLASS(BlueprintType)
class PHYSICSSYSTEM_API USystem07 : public UObject
{
    GENERATED_BODY()

public:
    USystem07();
    
    UFUNCTION(BlueprintCallable, Category = "PhysicsSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "PhysicsSystem")
    void Tick(float DeltaTime);
};
