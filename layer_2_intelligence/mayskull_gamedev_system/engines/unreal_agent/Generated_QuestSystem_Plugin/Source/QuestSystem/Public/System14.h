#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System14.generated.h"

UCLASS(BlueprintType)
class QUESTSYSTEM_API USystem14 : public UObject
{
    GENERATED_BODY()

public:
    USystem14();
    
    UFUNCTION(BlueprintCallable, Category = "QuestSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "QuestSystem")
    void Execute();
};
