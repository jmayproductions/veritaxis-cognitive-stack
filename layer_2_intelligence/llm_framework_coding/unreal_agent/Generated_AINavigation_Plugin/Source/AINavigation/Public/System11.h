#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System11.generated.h"

UCLASS(BlueprintType)
class AINAVIGATION_API USystem11 : public UObject
{
    GENERATED_BODY()

public:
    USystem11();
    
    UFUNCTION(BlueprintCallable, Category = "AINavigation")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AINavigation")
    void Tick(float DeltaTime);
};
