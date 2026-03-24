#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System08.generated.h"

UCLASS(BlueprintType)
class WEATHERSYSTEM_API USystem08 : public UObject
{
    GENERATED_BODY()

public:
    USystem08();
    
    UFUNCTION(BlueprintCallable, Category = "WeatherSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "WeatherSystem")
    void Execute();
};
