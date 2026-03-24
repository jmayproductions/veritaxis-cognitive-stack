#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System10.generated.h"

UCLASS(BlueprintType)
class DIALOGUESYSTEM_API USystem10 : public UObject
{
    GENERATED_BODY()

public:
    USystem10();
    
    UFUNCTION(BlueprintCallable, Category = "DialogueSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "DialogueSystem")
    void Execute();
};
