#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System09.generated.h"

UCLASS(BlueprintType)
class LANDSCAPESYSTEM_API USystem09 : public UObject
{
    GENERATED_BODY()

public:
    USystem09();
    
    UFUNCTION(BlueprintCallable, Category = "LandscapeSystem")
    void Initialize();
};
