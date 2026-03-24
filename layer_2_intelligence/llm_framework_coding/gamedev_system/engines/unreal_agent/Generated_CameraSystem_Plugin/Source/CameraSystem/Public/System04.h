#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System04.generated.h"

UCLASS(BlueprintType)
class CAMERASYSTEM_API USystem04 : public UObject
{
    GENERATED_BODY()

public:
    USystem04();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Execute();
};
