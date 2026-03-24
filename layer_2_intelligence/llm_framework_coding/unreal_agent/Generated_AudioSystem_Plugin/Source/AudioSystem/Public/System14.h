#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System14.generated.h"

UCLASS(BlueprintType)
class AUDIOSYSTEM_API USystem14 : public UObject
{
    GENERATED_BODY()

public:
    USystem14();
    
    UFUNCTION(BlueprintCallable, Category = "AudioSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AudioSystem")
    void Tick(float DeltaTime);
};
