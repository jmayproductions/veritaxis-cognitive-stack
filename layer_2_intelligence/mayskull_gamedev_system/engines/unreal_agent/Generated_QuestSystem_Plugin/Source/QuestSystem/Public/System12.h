#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System12.generated.h"

UCLASS(BlueprintType)
class QUESTSYSTEM_API USystem12 : public UObject
{
    GENERATED_BODY()

public:
    USystem12();
    
    UFUNCTION(BlueprintCallable, Category = "QuestSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "QuestSystem")
    void Execute();
};
