#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System15.generated.h"

UCLASS(BlueprintType)
class ANIMATIONSYSTEM_API USystem15 : public UObject
{
    GENERATED_BODY()

public:
    USystem15();
    
    UFUNCTION(BlueprintCallable, Category = "AnimationSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AnimationSystem")
    void Tick(float DeltaTime);
};
