#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System07.generated.h"

UCLASS(BlueprintType)
class MATERIALSYSTEM_API USystem07 : public UObject
{
    GENERATED_BODY()

public:
    USystem07();
    
    UFUNCTION(BlueprintCallable, Category = "MaterialSystem")
    void Initialize();
};
