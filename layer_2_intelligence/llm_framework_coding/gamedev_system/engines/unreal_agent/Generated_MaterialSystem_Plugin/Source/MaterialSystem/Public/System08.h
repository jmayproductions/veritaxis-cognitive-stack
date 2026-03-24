#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System08.generated.h"

UCLASS(BlueprintType)
class MATERIALSYSTEM_API USystem08 : public UObject
{
    GENERATED_BODY()

public:
    USystem08();
    
    UFUNCTION(BlueprintCallable, Category = "MaterialSystem")
    void Initialize();
};
