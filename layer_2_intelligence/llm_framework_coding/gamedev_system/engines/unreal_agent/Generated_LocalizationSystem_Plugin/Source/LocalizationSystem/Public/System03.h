#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System03.generated.h"

UCLASS(BlueprintType)
class LOCALIZATIONSYSTEM_API USystem03 : public UObject
{
    GENERATED_BODY()

public:
    USystem03();
    
    UFUNCTION(BlueprintCallable, Category = "LocalizationSystem")
    void Initialize();
};
