#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System11.generated.h"

UCLASS(BlueprintType)
class AUDIOSYSTEM_API USystem11 : public UObject
{
    GENERATED_BODY()

public:
    USystem11();
    
    UFUNCTION(BlueprintCallable, Category = "AudioSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AudioSystem")
    void Tick(float DeltaTime);
};
