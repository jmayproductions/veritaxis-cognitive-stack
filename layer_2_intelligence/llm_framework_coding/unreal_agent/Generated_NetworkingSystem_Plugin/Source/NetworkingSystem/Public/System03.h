#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System03.generated.h"

UCLASS(BlueprintType)
class NETWORKINGSYSTEM_API USystem03 : public UObject
{
    GENERATED_BODY()

public:
    USystem03();
    
    UFUNCTION(BlueprintCallable, Category = "NetworkingSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "NetworkingSystem")
    void Tick(float DeltaTime);
};
