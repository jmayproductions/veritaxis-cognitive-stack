#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System10.generated.h"

UCLASS(BlueprintType)
class WEATHERSYSTEM_API USystem10 : public UObject
{
    GENERATED_BODY()

public:
    USystem10();
    
    UFUNCTION(BlueprintCallable, Category = "WeatherSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "WeatherSystem")
    void Execute();
};
