#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System03.generated.h"

UCLASS(BlueprintType)
class PCGSYSTEM_API USystem03 : public UObject
{
    GENERATED_BODY()

public:
    USystem03();
    
    UFUNCTION(BlueprintCallable, Category = "PCGSystem")
    void Initialize();
};
