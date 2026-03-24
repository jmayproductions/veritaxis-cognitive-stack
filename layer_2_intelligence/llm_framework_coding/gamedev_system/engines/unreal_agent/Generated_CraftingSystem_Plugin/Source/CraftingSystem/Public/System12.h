#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System12.generated.h"

UCLASS(BlueprintType)
class CRAFTINGSYSTEM_API USystem12 : public UObject
{
    GENERATED_BODY()

public:
    USystem12();
    
    UFUNCTION(BlueprintCallable, Category = "CraftingSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "CraftingSystem")
    void Execute();
};
