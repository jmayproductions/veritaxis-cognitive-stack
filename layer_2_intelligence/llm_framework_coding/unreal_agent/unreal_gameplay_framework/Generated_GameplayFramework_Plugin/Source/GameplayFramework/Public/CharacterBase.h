// Enhanced Character Base Class

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "CharacterBase.generated.h"

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnHealthChanged, float, NewHealth);
DECLARE_DYNAMIC_MULTICAST_DELEGATE(FOnDeath);

UCLASS(Blueprintable)
class GAMEPLAYFRAMEWORK_API ACharacterBase : public ACharacter
{
    GENERATED_BODY()

public:
    ACharacterBase();

    virtual void BeginPlay() override;
    virtual void Tick(float DeltaTime) override;
    virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

    // Health System
    UFUNCTION(BlueprintCallable, Category = "Character|Health")
    virtual float TakeDamage(float DamageAmount, struct FDamageEvent const& DamageEvent, 
        class AController* EventInstigator, AActor* DamageCauser) override;

    UFUNCTION(BlueprintPure, Category = "Character|Health")
    float GetHealth() const { return Health; }

    UFUNCTION(BlueprintPure, Category = "Character|Health")
    float GetMaxHealth() const { return MaxHealth; }

    UFUNCTION(BlueprintCallable, Category = "Character|Health")
    void Heal(float Amount);

    UFUNCTION(BlueprintPure, Category = "Character|Health")
    bool IsDead() const { return bIsDead; }

    // Team System
    UFUNCTION(BlueprintCallable, Category = "Character|Team")
    void SetTeamID(int32 NewTeamID) { TeamID = NewTeamID; }

    UFUNCTION(BlueprintPure, Category = "Character|Team")
    int32 GetTeamID() const { return TeamID; }

    // Events
    UPROPERTY(BlueprintAssignable, Category = "Character|Events")
    FOnHealthChanged OnHealthChanged;

    UPROPERTY(BlueprintAssignable, Category = "Character|Events")
    FOnDeath OnDeath;

protected:
    UPROPERTY(EditDefaultsOnly, BlueprintReadWrite, Category = "Character|Health")
    float MaxHealth;

    UPROPERTY(ReplicatedUsing = OnRep_Health, BlueprintReadOnly, Category = "Character|Health")
    float Health;

    UPROPERTY(ReplicatedUsing = OnRep_IsDead, BlueprintReadOnly, Category = "Character|Health")
    bool bIsDead;

    UPROPERTY(Replicated, BlueprintReadOnly, Category = "Character|Team")
    int32 TeamID;

    UFUNCTION()
    virtual void OnRep_Health();

    UFUNCTION()
    virtual void OnRep_IsDead();

    UFUNCTION(BlueprintImplementableEvent, Category = "Character|Events")
    void OnDeathEvent();

    virtual void Die();

    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;
};
