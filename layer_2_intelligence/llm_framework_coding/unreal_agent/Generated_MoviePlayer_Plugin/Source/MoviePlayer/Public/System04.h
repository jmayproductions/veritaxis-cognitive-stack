#pragma once
#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "System04.generated.h"

UCLASS(BlueprintType)
class MOVIEPLAYER_API USystem04 : public UObject
{
    GENERATED_BODY()

public:
    USystem04();
    
    UFUNCTION(BlueprintCallable, Category = "MoviePlayer")
    void Initialize();
};
