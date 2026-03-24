// Enhanced Character Implementation

#include "CharacterBase.h"
#include "Net/UnrealNetwork.h"
#include "GameFramework/CharacterMovementComponent.h"

ACharacterBase::ACharacterBase()
{
    PrimaryActorTick.bCanEverTick = true;
    bReplicates = true;
    
    MaxHealth = 100.0f;
    Health = MaxHealth;
    bIsDead = false;
    TeamID = 0;
}

void ACharacterBase::BeginPlay()
{
    Super::BeginPlay();
    Health = MaxHealth;
}

void ACharacterBase::Tick(float DeltaTime)
{
    Super::Tick(DeltaTime);
}

void ACharacterBase::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
}

float ACharacterBase::TakeDamage(float DamageAmount, FDamageEvent const& DamageEvent, 
    AController* EventInstigator, AActor* DamageCauser)
{
    if (bIsDead || DamageAmount <= 0.0f)
    {
        return 0.0f;
    }

    const float ActualDamage = Super::TakeDamage(DamageAmount, DamageEvent, EventInstigator, DamageCauser);
    
    Health = FMath::Max(Health - ActualDamage, 0.0f);
    OnHealthChanged.Broadcast(Health);

    if (Health <= 0.0f && !bIsDead)
    {
        Die();
    }

    return ActualDamage;
}

void ACharacterBase::Heal(float Amount)
{
    if (bIsDead || Amount <= 0.0f)
    {
        return;
    }

    Health = FMath::Min(Health + Amount, MaxHealth);
    OnHealthChanged.Broadcast(Health);
}

void ACharacterBase::Die()
{
    bIsDead = true;
    
    // Disable collision
    GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    GetCharacterMovement()->DisableMovement();
    
    OnDeath.Broadcast();
    OnDeathEvent();
}

void ACharacterBase::OnRep_Health()
{
    OnHealthChanged.Broadcast(Health);
}

void ACharacterBase::OnRep_IsDead()
{
    if (bIsDead)
    {
        Die();
    }
}

void ACharacterBase::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    
    DOREPLIFETIME(ACharacterBase, Health);
    DOREPLIFETIME(ACharacterBase, bIsDead);
    DOREPLIFETIME(ACharacterBase, TeamID);
}
