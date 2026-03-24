#include "PlayerControllerBase.h"

APlayerControllerBase::APlayerControllerBase()
{
}

void APlayerControllerBase::BeginPlay()
{
    Super::BeginPlay();
}

void APlayerControllerBase::ShowDamageNumber(FVector WorldLocation, float DamageAmount)
{
    ClientShowDamageNumber(WorldLocation, DamageAmount);
}

void APlayerControllerBase::ClientShowDamageNumber_Implementation(FVector WorldLocation, float DamageAmount)
{
    // Create and show damage number widget
}
