// Base Gameplay Ability Implementation

#include "GameplayAbilityBase.h"
#include "AbilitySystemComponent.h"
#include "GameFramework/Character.h"

UGameplayAbilityBase::UGameplayAbilityBase()
{
    InstancingPolicy = EGameplayAbilityInstancingPolicy::InstancedPerActor;
    ActivationPolicy = EAbilityActivationPolicy::OnInputTriggered;
}

void UGameplayAbilityBase::ActivateAbility(const FGameplayAbilitySpecHandle Handle, 
    const FGameplayAbilityActorInfo* ActorInfo, const FGameplayAbilityActivationInfo ActivationInfo, 
    const FGameplayEventData* TriggerEventData)
{
    if (!CommitAbility(Handle, ActorInfo, ActivationInfo))
    {
        FGameplayTagContainer FailureTags;
        FailureTags.AddTag(FGameplayTag::RequestGameplayTag(FName("Ability.ActivationFailed")));
        OnAbilityFailed(FailureTags);
        EndAbility(Handle, ActorInfo, ActivationInfo, true, true);
        return;
    }

    // Play animation if specified
    PlayAbilityMontage();

    // Call Blueprint event
    OnAbilityActivated();

    Super::ActivateAbility(Handle, ActorInfo, ActivationInfo, TriggerEventData);
}

void UGameplayAbilityBase::EndAbility(const FGameplayAbilitySpecHandle Handle, 
    const FGameplayAbilityActorInfo* ActorInfo, const FGameplayAbilityActivationInfo ActivationInfo, 
    bool bReplicateEndAbility, bool bWasCancelled)
{
    Super::EndAbility(Handle, ActorInfo, ActivationInfo, bReplicateEndAbility, bWasCancelled);
}

void UGameplayAbilityBase::PlayAbilityMontage()
{
    if (!ActivationMontage)
    {
        return;
    }

    ACharacter* Character = Cast<ACharacter>(GetAvatarActorFromActorInfo());
    if (Character && Character->GetMesh())
    {
        Character->PlayAnimMontage(ActivationMontage);
    }
}

AActor* UGameplayAbilityBase::GetAvatarActorFromActorInfo() const
{
    if (CurrentActorInfo)
    {
        return CurrentActorInfo->AvatarActor.Get();
    }
    return nullptr;
}
