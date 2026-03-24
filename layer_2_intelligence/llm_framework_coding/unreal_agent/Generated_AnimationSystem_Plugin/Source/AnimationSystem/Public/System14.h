#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System14.generated.h"

UCLASS(BlueprintType)
class ANIMATIONSYSTEM_API USystem14 : public UObject
{
    GENERATED_BODY()

public:
    USystem14();
    
    UFUNCTION(BlueprintCallable, Category = "AnimationSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AnimationSystem")
    void Tick(float DeltaTime);
};
