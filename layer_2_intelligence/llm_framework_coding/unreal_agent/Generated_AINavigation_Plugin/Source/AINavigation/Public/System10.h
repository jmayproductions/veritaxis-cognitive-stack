#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System10.generated.h"

UCLASS(BlueprintType)
class AINAVIGATION_API USystem10 : public UObject
{
    GENERATED_BODY()

public:
    USystem10();
    
    UFUNCTION(BlueprintCallable, Category = "AINavigation")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AINavigation")
    void Tick(float DeltaTime);
};
