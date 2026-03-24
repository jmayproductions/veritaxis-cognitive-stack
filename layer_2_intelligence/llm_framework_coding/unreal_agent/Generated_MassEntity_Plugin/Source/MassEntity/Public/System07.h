#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System07.generated.h"

UCLASS(BlueprintType)
class MASSENTITY_API USystem07 : public UObject
{
    GENERATED_BODY()

public:
    USystem07();
    
    UFUNCTION(BlueprintCallable, Category = "MassEntity")
    void Initialize();
};
