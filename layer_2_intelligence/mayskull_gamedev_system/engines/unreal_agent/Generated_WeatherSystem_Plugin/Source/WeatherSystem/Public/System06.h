#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System06.generated.h"

UCLASS(BlueprintType)
class WEATHERSYSTEM_API USystem06 : public UObject
{
    GENERATED_BODY()

public:
    USystem06();
    
    UFUNCTION(BlueprintCallable, Category = "WeatherSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "WeatherSystem")
    void Execute();
};
