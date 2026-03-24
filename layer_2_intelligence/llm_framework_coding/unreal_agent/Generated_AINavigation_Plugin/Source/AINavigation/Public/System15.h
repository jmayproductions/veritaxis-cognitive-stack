#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System15.generated.h"

UCLASS(BlueprintType)
class AINAVIGATION_API USystem15 : public UObject
{
    GENERATED_BODY()

public:
    USystem15();
    
    UFUNCTION(BlueprintCallable, Category = "AINavigation")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AINavigation")
    void Tick(float DeltaTime);
};
