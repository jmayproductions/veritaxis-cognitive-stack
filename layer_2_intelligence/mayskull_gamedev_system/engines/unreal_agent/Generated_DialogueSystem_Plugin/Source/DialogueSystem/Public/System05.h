#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System05.generated.h"

UCLASS(BlueprintType)
class DIALOGUESYSTEM_API USystem05 : public UObject
{
    GENERATED_BODY()

public:
    USystem05();
    
    UFUNCTION(BlueprintCallable, Category = "DialogueSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "DialogueSystem")
    void Execute();
};
