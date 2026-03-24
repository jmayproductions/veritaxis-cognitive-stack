#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System15.generated.h"

UCLASS(BlueprintType)
class NETWORKINGSYSTEM_API USystem15 : public UObject
{
    GENERATED_BODY()

public:
    USystem15();
    
    UFUNCTION(BlueprintCallable, Category = "NetworkingSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "NetworkingSystem")
    void Tick(float DeltaTime);
};
