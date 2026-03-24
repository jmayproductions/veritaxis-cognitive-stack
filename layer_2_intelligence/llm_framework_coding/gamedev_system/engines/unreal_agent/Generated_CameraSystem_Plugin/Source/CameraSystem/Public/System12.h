#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System12.generated.h"

UCLASS(BlueprintType)
class CAMERASYSTEM_API USystem12 : public UObject
{
    GENERATED_BODY()

public:
    USystem12();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Execute();
};
