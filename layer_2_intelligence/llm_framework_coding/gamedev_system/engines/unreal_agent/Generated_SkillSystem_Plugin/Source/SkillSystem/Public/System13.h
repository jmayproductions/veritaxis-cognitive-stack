#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System13.generated.h"

UCLASS(BlueprintType)
class SKILLSYSTEM_API USystem13 : public UObject
{
    GENERATED_BODY()

public:
    USystem13();
    
    UFUNCTION(BlueprintCallable, Category = "SkillSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "SkillSystem")
    void Execute();
};
