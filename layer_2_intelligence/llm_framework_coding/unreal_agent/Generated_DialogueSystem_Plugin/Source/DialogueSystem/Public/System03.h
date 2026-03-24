#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System03.generated.h"

UCLASS(BlueprintType)
class DIALOGUESYSTEM_API USystem03 : public UObject
{
    GENERATED_BODY()

public:
    USystem03();
    
    UFUNCTION(BlueprintCallable, Category = "DialogueSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "DialogueSystem")
    void Execute();
};
