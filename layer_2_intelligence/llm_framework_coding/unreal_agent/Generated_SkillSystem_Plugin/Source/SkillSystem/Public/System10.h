#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System10.generated.h"

UCLASS(BlueprintType)
class SKILLSYSTEM_API USystem10 : public UObject
{
    GENERATED_BODY()

public:
    USystem10();
    
    UFUNCTION(BlueprintCallable, Category = "SkillSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "SkillSystem")
    void Execute();
};
