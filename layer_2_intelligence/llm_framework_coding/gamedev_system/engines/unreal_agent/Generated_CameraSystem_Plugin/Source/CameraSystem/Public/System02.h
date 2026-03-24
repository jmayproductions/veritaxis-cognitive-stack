#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System02.generated.h"

UCLASS(BlueprintType)
class CAMERASYSTEM_API USystem02 : public UObject
{
    GENERATED_BODY()

public:
    USystem02();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Execute();
};
