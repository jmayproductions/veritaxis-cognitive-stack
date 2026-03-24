#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System06.generated.h"

UCLASS(BlueprintType)
class INPUTSYSTEM_API USystem06 : public UObject
{
    GENERATED_BODY()

public:
    USystem06();
    
    UFUNCTION(BlueprintCallable, Category = "InputSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "InputSystem")
    void Execute();
};
