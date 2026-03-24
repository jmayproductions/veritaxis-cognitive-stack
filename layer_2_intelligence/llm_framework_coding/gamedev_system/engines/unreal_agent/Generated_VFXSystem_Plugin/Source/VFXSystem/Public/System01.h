#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System01.generated.h"

UCLASS(BlueprintType)
class VFXSYSTEM_API USystem01 : public UObject
{
    GENERATED_BODY()

public:
    USystem01();
    
    UFUNCTION(BlueprintCallable, Category = "VFXSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "VFXSystem")
    void Tick(float DeltaTime);
};
