// Enhanced Game Mode Base

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameModeBaseEnhanced.generated.h"

UCLASS()
class GAMEPLAYFRAMEWORK_API AGameModeBaseEnhanced : public AGameModeBase
{
    GENERATED_BODY()

public:
    AGameModeBaseEnhanced();

    virtual void BeginPlay() override;
    virtual void Tick(float DeltaTime) override;

    UFUNCTION(BlueprintCallable, Category = "GameMode")
    void RegisterPlayerDeath(AController* Victim, AController* Killer);

    UFUNCTION(BlueprintCallable, Category = "GameMode")
    void RespawnPlayer(AController* Controller);

protected:
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "GameMode")
    float RespawnDelay;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "GameMode")
    bool bAllowRespawn;

    UFUNCTION(BlueprintImplementableEvent, Category = "GameMode")
    void OnPlayerDeath(AController* Victim, AController* Killer);

    virtual AActor* FindPlayerStart_Implementation(AController* Player, const FString& IncomingName) override;
};
