#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System07.generated.h"

UCLASS(BlueprintType)
class ANIMATIONSYSTEM_API USystem07 : public UObject
{
    GENERATED_BODY()

public:
    USystem07();
    
    UFUNCTION(BlueprintCallable, Category = "AnimationSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AnimationSystem")
    void Tick(float DeltaTime);
};
