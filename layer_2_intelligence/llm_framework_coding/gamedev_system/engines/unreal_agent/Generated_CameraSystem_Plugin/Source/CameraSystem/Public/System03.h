#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System03.generated.h"

UCLASS(BlueprintType)
class CAMERASYSTEM_API USystem03 : public UObject
{
    GENERATED_BODY()

public:
    USystem03();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "CameraSystem")
    void Execute();
};
