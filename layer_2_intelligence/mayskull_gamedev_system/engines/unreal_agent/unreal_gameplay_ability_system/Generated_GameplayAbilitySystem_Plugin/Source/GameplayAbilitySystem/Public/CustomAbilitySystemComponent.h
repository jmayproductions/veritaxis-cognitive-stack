// Enhanced Ability System Component with custom features

#pragma once

#include "CoreMinimal.h"
#include "AbilitySystemComponent.h"
#include "CustomAbilitySystemComponent.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FOnAbilityGranted, UGameplayAbility*, Ability, int32, Level);
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnAbilityRemoved, UGameplayAbility*, Ability);

/**
 * Enhanced Ability System Component with additional features
 * - Ability queuing
 * - Enhanced networking
 * - Debug visualization
 * - Performance optimizations
 */
UCLASS(BlueprintType, Blueprintable, ClassGroup=(AbilitySystem), meta=(BlueprintSpawnableComponent))
class GAMEPLAYABILITYSYSTEM_API UCustomAbilitySystemComponent : public UAbilitySystemComponent
{
    GENERATED_BODY()

public:
    UCustomAbilitySystemComponent();

    // Enhanced ability granting with callbacks
    UFUNCTION(BlueprintCallable, Category = "Abilities")
    FGameplayAbilitySpecHandle GrantAbilityWithCallback(TSubclassOf<UGameplayAbility> Ability, int32 Level = 1);

    // Ability queuing system
    UFUNCTION(BlueprintCallable, Category = "Abilities")
    bool TryQueueAbility(TSubclassOf<UGameplayAbility> Ability);

    UFUNCTION(BlueprintCallable, Category = "Abilities")
    void ProcessAbilityQueue();

    // Cooldown queries
    UFUNCTION(BlueprintPure, Category = "Abilities")
    float GetCooldownTimeRemaining(TSubclassOf<UGameplayAbility> Ability) const;

    UFUNCTION(BlueprintPure, Category = "Abilities")
    bool IsAbilityOnCooldown(TSubclassOf<UGameplayAbility> Ability) const;

    // Input binding
    UFUNCTION(BlueprintCallable, Category = "Abilities")
    void BindAbilityToInputComponent(UInputComponent* InputComponent);

    // Debug
    UFUNCTION(BlueprintCallable, Category = "Abilities|Debug")
    void DebugShowActiveAbilities();

    UPROPERTY(BlueprintAssignable, Category = "Abilities")
    FOnAbilityGranted OnAbilityGranted;

    UPROPERTY(BlueprintAssignable, Category = "Abilities")
    FOnAbilityRemoved OnAbilityRemoved;

protected:
    virtual void BeginPlay() override;
    virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
    UPROPERTY()
    TArray<TSubclassOf<UGameplayAbility>> QueuedAbilities;

    UPROPERTY()
    TMap<TSubclassOf<UGameplayAbility>, float> CooldownCache;

    void UpdateCooldownCache();
};
