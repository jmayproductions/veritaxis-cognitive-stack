#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System02.generated.h"

UCLASS(BlueprintType)
class SUBSYSTEMFRAMEWORK_API USystem02 : public UObject
{
    GENERATED_BODY()

public:
    USystem02();
    
    UFUNCTION(BlueprintCallable, Category = "SubsystemFramework")
    void Initialize();
};
