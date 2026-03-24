#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System06.generated.h"

UCLASS(BlueprintType)
class SAVESYSTEM_API USystem06 : public UObject
{
    GENERATED_BODY()

public:
    USystem06();
    
    UFUNCTION(BlueprintCallable, Category = "SaveSystem")
    void Initialize();
};
