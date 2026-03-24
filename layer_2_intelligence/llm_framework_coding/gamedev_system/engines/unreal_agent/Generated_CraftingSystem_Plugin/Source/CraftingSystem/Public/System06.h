#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System06.generated.h"

UCLASS(BlueprintType)
class CRAFTINGSYSTEM_API USystem06 : public UObject
{
    GENERATED_BODY()

public:
    USystem06();
    
    UFUNCTION(BlueprintCallable, Category = "CraftingSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "CraftingSystem")
    void Execute();
};
