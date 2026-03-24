#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System05.generated.h"

UCLASS(BlueprintType)
class ANIMATIONSYSTEM_API USystem05 : public UObject
{
    GENERATED_BODY()

public:
    USystem05();
    
    UFUNCTION(BlueprintCallable, Category = "AnimationSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AnimationSystem")
    void Tick(float DeltaTime);
};
