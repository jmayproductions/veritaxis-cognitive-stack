#include "GameModeBaseEnhanced.h"
#include "GameFramework/PlayerStart.h"
#include "EngineUtils.h"

AGameModeBaseEnhanced::AGameModeBaseEnhanced()
{
    PrimaryActorTick.bCanEverTick = true;
    RespawnDelay = 5.0f;
    bAllowRespawn = true;
}

void AGameModeBaseEnhanced::BeginPlay()
{
    Super::BeginPlay();
}

void AGameModeBaseEnhanced::Tick(float DeltaTime)
{
    Super::Tick(DeltaTime);
}

void AGameModeBaseEnhanced::RegisterPlayerDeath(AController* Victim, AController* Killer)
{
    OnPlayerDeath(Victim, Killer);

    if (bAllowRespawn && Victim)
    {
        FTimerHandle RespawnTimer;
        FTimerDelegate RespawnDelegate;
        RespawnDelegate.BindUFunction(this, FName("RespawnPlayer"), Victim);
        GetWorldTimerManager().SetTimer(RespawnTimer, RespawnDelegate, RespawnDelay, false);
    }
}

void AGameModeBaseEnhanced::RespawnPlayer(AController* Controller)
{
    if (Controller && Controller->GetPawn())
    {
        Controller->GetPawn()->Destroy();
    }

    RestartPlayer(Controller);
}

AActor* AGameModeBaseEnhanced::FindPlayerStart_Implementation(AController* Player, const FString& IncomingName)
{
    // Find random player start
    TArray<AActor*> PlayerStarts;
    for (TActorIterator<APlayerStart> It(GetWorld()); It; ++It)
    {
        PlayerStarts.Add(*It);
    }

    if (PlayerStarts.Num() > 0)
    {
        return PlayerStarts[FMath::RandRange(0, PlayerStarts.Num() - 1)];
    }

    return Super::FindPlayerStart_Implementation(Player, IncomingName);
}
