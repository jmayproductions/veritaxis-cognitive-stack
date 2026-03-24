#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System16.generated.h"

UCLASS(BlueprintType)
class AINAVIGATION_API USystem16 : public UObject
{
    GENERATED_BODY()

public:
    USystem16();
    
    UFUNCTION(BlueprintCallable, Category = "AINavigation")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AINavigation")
    void Tick(float DeltaTime);
};
