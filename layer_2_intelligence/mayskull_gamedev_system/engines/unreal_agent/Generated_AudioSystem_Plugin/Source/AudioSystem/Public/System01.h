#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System01.generated.h"

UCLASS(BlueprintType)
class AUDIOSYSTEM_API USystem01 : public UObject
{
    GENERATED_BODY()

public:
    USystem01();
    
    UFUNCTION(BlueprintCallable, Category = "AudioSystem")
    void Initialize();
    
    UFUNCTION(BlueprintCallable, Category = "AudioSystem")
    void Tick(float DeltaTime);
};
