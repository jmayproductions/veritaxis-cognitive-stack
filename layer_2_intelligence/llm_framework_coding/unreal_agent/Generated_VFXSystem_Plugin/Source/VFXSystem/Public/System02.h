#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System02.generated.h"

UCLASS(BlueprintType)
class VFXSYSTEM_API USystem02 : public UObject
{
    GENERATED_BODY()

public:
    USystem02();
    
    UFUNCTION(BlueprintCallable, Category = "VFXSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "VFXSystem")
    void Tick(float DeltaTime);
};
