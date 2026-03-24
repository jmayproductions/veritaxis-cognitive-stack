#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System04.generated.h"

UCLASS(BlueprintType)
class DIALOGUESYSTEM_API USystem04 : public UObject
{
    GENERATED_BODY()

public:
    USystem04();
    
    UFUNCTION(BlueprintCallable, Category = "DialogueSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "DialogueSystem")
    void Execute();
};
