// Base Gameplay Ability with common functionality

#pragma once

#include "CoreMinimal.h"
#include "Abilities/GameplayAbility.h"
#include "GameplayAbilityBase.generated.h"

UENUM(BlueprintType)
enum class EAbilityActivationPolicy : uint8
{
    OnInputTriggered,
    WhileInputActive,
    OnSpawn
};

/**
 * Base Gameplay Ability with enhanced features
 * All game abilities should inherit from this
 */
UCLASS(Abstract, Blueprintable)
class GAMEPLAYABILITYSYSTEM_API UGameplayAbilityBase : public UGameplayAbility
{
    GENERATED_BODY()

public:
    UGameplayAbilityBase();

    // Ability metadata
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Ability")
    FText AbilityName;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Ability")
    FText AbilityDescription;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Ability")
    UTexture2D* AbilityIcon;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Ability")
    EAbilityActivationPolicy ActivationPolicy;

    // Animation
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Animation")
    UAnimMontage* ActivationMontage;

    // Effects
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Effects")
    TSubclassOf<UGameplayEffect> CostEffect;

    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Effects")
    TSubclassOf<UGameplayEffect> CooldownEffect;

    // Blueprint events
    UFUNCTION(BlueprintImplementableEvent, Category = "Ability")
    void OnAbilityActivated();

    UFUNCTION(BlueprintImplementableEvent, Category = "Ability")
    void OnAbilityFailed(const FGameplayTagContainer& FailedReason);

protected:
    virtual void ActivateAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
        const FGameplayAbilityActivationInfo ActivationInfo, const FGameplayEventData* TriggerEventData) override;

    virtual void EndAbility(const FGameplayAbilitySpecHandle Handle, const FGameplayAbilityActorInfo* ActorInfo,
        const FGameplayAbilityActivationInfo ActivationInfo, bool bReplicateEndAbility, bool bWasCancelled) override;

    UFUNCTION(BlueprintCallable, Category = "Ability")
    void PlayAbilityMontage();

    UFUNCTION(BlueprintPure, Category = "Ability")
    AActor* GetAvatarActorFromActorInfo() const;
};
