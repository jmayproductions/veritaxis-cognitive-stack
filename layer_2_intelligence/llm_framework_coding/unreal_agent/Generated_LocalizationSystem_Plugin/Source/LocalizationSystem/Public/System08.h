#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System08.generated.h"

UCLASS(BlueprintType)
class LOCALIZATIONSYSTEM_API USystem08 : public UObject
{
    GENERATED_BODY()

public:
    USystem08();
    
    UFUNCTION(BlueprintCallable, Category = "LocalizationSystem")
    void Initialize();
};
