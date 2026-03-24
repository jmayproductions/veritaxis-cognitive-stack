#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System05.generated.h"

UCLASS(BlueprintType)
class CAMERASYSTEM_API USystem05 : public UObject
{
    GENERATED_BODY()

public:
    USystem05();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Execute();
};
