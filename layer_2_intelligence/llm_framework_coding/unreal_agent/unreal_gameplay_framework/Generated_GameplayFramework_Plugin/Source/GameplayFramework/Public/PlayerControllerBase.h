// Enhanced Player Controller

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/PlayerController.h"
#include "PlayerControllerBase.generated.h"

UCLASS()
class GAMEPLAYFRAMEWORK_API APlayerControllerBase : public APlayerController
{
    GENERATED_BODY()

public:
    APlayerControllerBase();

    virtual void BeginPlay() override;
    
    UFUNCTION(BlueprintCallable, Category = "PlayerController")
    void ShowDamageNumber(FVector WorldLocation, float DamageAmount);

    UFUNCTION(Client, Reliable)
    void ClientShowDamageNumber(FVector WorldLocation, float DamageAmount);

protected:
    UPROPERTY(EditDefaultsOnly, Category = "UI")
    TSubclassOf<class UUserWidget> DamageNumberClass;
};
