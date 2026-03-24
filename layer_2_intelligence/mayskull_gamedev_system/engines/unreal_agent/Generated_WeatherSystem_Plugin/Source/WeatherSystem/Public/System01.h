#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System01.generated.h"

UCLASS(BlueprintType)
class WEATHERSYSTEM_API USystem01 : public UObject
{
    GENERATED_BODY()

public:
    USystem01();
    
    UFUNCTION(BlueprintCallable, Category = "WeatherSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "WeatherSystem")
    void Execute();
};
