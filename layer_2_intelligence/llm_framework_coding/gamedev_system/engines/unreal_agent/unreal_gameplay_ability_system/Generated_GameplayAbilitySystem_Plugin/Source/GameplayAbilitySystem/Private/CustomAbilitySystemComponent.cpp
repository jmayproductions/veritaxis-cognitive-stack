// Enhanced Ability System Component Implementation

#include "CustomAbilitySystemComponent.h"
#include "AbilitySystemGlobals.h"
#include "GameplayAbility.h"

UCustomAbilitySystemComponent::UCustomAbilitySystemComponent()
{
    PrimaryComponentTick.bCanEverTick = true;
    PrimaryComponentTick.bStartWithTickEnabled = true;
}

void UCustomAbilitySystemComponent::BeginPlay()
{
    Super::BeginPlay();
    
    // Initialize cooldown cache
    UpdateCooldownCache();
}

void UCustomAbilitySystemComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
    Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
    
    // Process queued abilities
    ProcessAbilityQueue();
    
    // Update cooldowns
    UpdateCooldownCache();
}

FGameplayAbilitySpecHandle UCustomAbilitySystemComponent::GrantAbilityWithCallback(TSubclassOf<UGameplayAbility> Ability, int32 Level)
{
    if (!Ability)
    {
        return FGameplayAbilitySpecHandle();
    }

    FGameplayAbilitySpec AbilitySpec(Ability, Level, INDEX_NONE, GetOwner());
    FGameplayAbilitySpecHandle Handle = GiveAbility(AbilitySpec);
    
    if (Handle.IsValid())
    {
        UGameplayAbility* AbilityCDO = Ability->GetDefaultObject<UGameplayAbility>();
        OnAbilityGranted.Broadcast(AbilityCDO, Level);
    }
    
    return Handle;
}

bool UCustomAbilitySystemComponent::TryQueueAbility(TSubclassOf<UGameplayAbility> Ability)
{
    if (!Ability || QueuedAbilities.Contains(Ability))
    {
        return false;
    }

    QueuedAbilities.Add(Ability);
    return true;
}

void UCustomAbilitySystemComponent::ProcessAbilityQueue()
{
    if (QueuedAbilities.Num() == 0)
    {
        return;
    }

    // Try to activate first queued ability
    TSubclassOf<UGameplayAbility> NextAbility = QueuedAbilities[0];
    
    if (NextAbility)
    {
        FGameplayAbilitySpec* Spec = FindAbilitySpecFromClass(NextAbility);
        if (Spec && Spec->Ability->CanActivateAbility(Spec->Handle, GetOwner()->GetAbilitySystemComponent()))
        {
            TryActivateAbility(Spec->Handle);
            QueuedAbilities.RemoveAt(0);
        }
    }
}

float UCustomAbilitySystemComponent::GetCooldownTimeRemaining(TSubclassOf<UGameplayAbility> Ability) const
{
    if (!Ability)
    {
        return 0.0f;
    }

    const float* CachedTime = CooldownCache.Find(Ability);
    return CachedTime ? *CachedTime : 0.0f;
}

bool UCustomAbilitySystemComponent::IsAbilityOnCooldown(TSubclassOf<UGameplayAbility> Ability) const
{
    return GetCooldownTimeRemaining(Ability) > 0.0f;
}

void UCustomAbilitySystemComponent::BindAbilityToInputComponent(UInputComponent* InputComponent)
{
    // Input binding implementation
    // This would typically be customized per project
}

void UCustomAbilitySystemComponent::DebugShowActiveAbilities()
{
    TArray<FGameplayAbilitySpec> ActiveAbilities = GetActivatableAbilities();
    
    UE_LOG(LogTemp, Log, TEXT("===== Active Abilities ====="));
    for (const FGameplayAbilitySpec& Spec : ActiveAbilities)
    {
        if (Spec.Ability)
        {
            UE_LOG(LogTemp, Log, TEXT("- %s (Level %d)"), *Spec.Ability->GetName(), Spec.Level);
        }
    }
}

void UCustomAbilitySystemComponent::UpdateCooldownCache()
{
    // Update cooldown cache for quick queries
    for (auto& Pair : CooldownCache)
    {
        if (Pair.Value > 0.0f)
        {
            Pair.Value -= GetWorld()->GetDeltaSeconds();
            if (Pair.Value < 0.0f)
            {
                Pair.Value = 0.0f;
            }
        }
    }
}
