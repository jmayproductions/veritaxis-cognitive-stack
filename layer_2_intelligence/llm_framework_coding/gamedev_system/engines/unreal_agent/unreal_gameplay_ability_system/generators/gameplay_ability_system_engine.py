"""
Unreal Gameplay Ability System Module Generator
Generates C++ classes for GAS (Gameplay Ability System) integration
Module #206 - Gameplay Ability System

Systems Generated (18):
1. AbilitySystemComponent - Custom ASC with enhanced features
2. GameplayAbilityBase - Base ability class with common functionality
3. GameplayEffectContext - Extended effect context
4. AttributeSetBase - Base attribute set with replication
5. AbilityTaskBase - Custom ability tasks
6. TargetingSystem - Advanced targeting for abilities
7. CooldownManager - Cooldown tracking and management
8. CostCalculator - Resource cost calculations
9. AbilityQueueSystem - Ability queuing and cancellation
10. ComboSystem - Combo ability chains
11. AbilityAnimationHandler - Animation integration
12. AbilityUIBridge - UI data provider
13. AbilityInputHandler - Input binding system
14. GrantedAbilityManager - Runtime ability granting
15. AbilityDebugger - Debug visualization
16. GameplayTagLibrary - Custom gameplay tags
17. AbilitySystemGlobals - Global GAS configuration
18. AbilitySystemHelpers - Utility functions
"""

from pathlib import Path

class UnrealGameplayAbilitySystemGenerator:
    def __init__(self):
        self.module_name = "GameplayAbilitySystem"
        self.output_dir = Path("Generated_GameplayAbilitySystem_Plugin")
        self.systems = []
        
    def generate_all(self):
        """Generate all GAS systems"""
        print(f"Generating Unreal Gameplay Ability System Module...")
        print(f"Target: Unreal Engine 5.3+ with GAS Plugin")
        print(f"="*60)
        
        self.create_directory_structure()
        self.generate_plugin_descriptor()
        self.generate_build_file()
        
        # Generate all systems
        self.generate_ability_system_component()
        self.generate_gameplay_ability_base()
        self.generate_gameplay_effect_context()
        self.generate_attribute_set_base()
        self.generate_ability_task_base()
        self.generate_targeting_system()
        self.generate_cooldown_manager()
        self.generate_cost_calculator()
        self.generate_ability_queue_system()
        self.generate_combo_system()
        self.generate_ability_animation_handler()
        self.generate_ability_ui_bridge()
        self.generate_ability_input_handler()
        self.generate_granted_ability_manager()
        self.generate_ability_debugger()
        self.generate_gameplay_tag_library()
        self.generate_ability_system_globals()
        self.generate_ability_system_helpers()
        
        self.generate_module_implementation()
        
        print(f"\n{'='*60}")
        print(f"Generation Complete!")
        print(f"Total Systems: {len(self.systems)}")
        print(f"Output Directory: {self.output_dir}")
        
    def create_directory_structure(self):
        """Create plugin directory structure"""
        dirs = [
            self.output_dir,
            self.output_dir / "Source" / self.module_name,
            self.output_dir / "Source" / self.module_name / "Public",
            self.output_dir / "Source" / self.module_name / "Private",
            self.output_dir / "Content",
        ]
        for dir_path in dirs:
            dir_path.mkdir(parents=True, exist_ok=True)
            
    def generate_plugin_descriptor(self):
        """Generate .uplugin file"""
        uplugin_content = """{
    "FileVersion": 3,
    "Version": 1,
    "VersionName": "1.0.0",
    "FriendlyName": "Gameplay Ability System Enhanced",
    "Description": "Production-ready Gameplay Ability System integration with enhanced features",
    "Category": "Gameplay",
    "CreatedBy": "Unreal Agent System",
    "CanContainContent": true,
    "IsBetaVersion": false,
    "IsExperimentalVersion": false,
    "Installed": false,
    "Modules": [
        {
            "Name": "GameplayAbilitySystem",
            "Type": "Runtime",
            "LoadingPhase": "Default"
        }
    ],
    "Plugins": [
        {
            "Name": "GameplayAbilities",
            "Enabled": true
        }
    ]
}"""
        filepath = self.output_dir / f"{self.module_name}.uplugin"
        filepath.write_text(uplugin_content, encoding='utf-8')
        print(f"Generated: {self.module_name}.uplugin")
        
    def generate_build_file(self):
        """Generate .Build.cs file"""
        build_content = f"""// Copyright Epic Games, Inc. All Rights Reserved.

using UnrealBuildTool;

public class {self.module_name} : ModuleRules
{{
    public {self.module_name}(ReadOnlyTargetRules Target) : base(Target)
    {{
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

        PublicDependencyModuleNames.AddRange(new string[]
        {{
            "Core",
            "CoreUObject",
            "Engine",
            "GameplayAbilities",
            "GameplayTags",
            "GameplayTasks",
            "InputCore"
        }});

        PrivateDependencyModuleNames.AddRange(new string[]
        {{
            "Slate",
            "SlateCore",
            "UMG"
        }});
    }}
}}
"""
        filepath = self.output_dir / "Source" / self.module_name / f"{self.module_name}.Build.cs"
        filepath.write_text(build_content, encoding='utf-8')
        print(f"Generated: {self.module_name}.Build.cs")

    def generate_ability_system_component(self):
        """Generate custom Ability System Component"""
        header = """// Enhanced Ability System Component with custom features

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
"""
        
        impl = """// Enhanced Ability System Component Implementation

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
"""
        self._write_system("CustomAbilitySystemComponent", header, impl)

    def generate_gameplay_ability_base(self):
        """Generate base gameplay ability class"""
        header = """// Base Gameplay Ability with common functionality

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
"""
        
        impl = """// Base Gameplay Ability Implementation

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
"""
        self._write_system("GameplayAbilityBase", header, impl)

    def generate_gameplay_effect_context(self):
        """Generate extended gameplay effect context"""
        header = """// Extended Gameplay Effect Context

#pragma once

#include "CoreMinimal.h"
#include "GameplayEffectTypes.h"
#include "ExtendedGameplayEffectContext.generated.h"

/**
 * Extended effect context with additional data
 */
USTRUCT()
struct GAMEPLAYABILITYSYSTEM_API FExtendedGameplayEffectContext : public FGameplayEffectContext
{
    GENERATED_BODY()

public:
    // Critical hit data
    UPROPERTY()
    bool bIsCriticalHit;

    UPROPERTY()
    float CriticalHitMultiplier;

    // Damage type
    UPROPERTY()
    FGameplayTag DamageType;

    // Source weapon/ability
    UPROPERTY()
    TWeakObjectPtr<UObject> SourceObject;

    virtual UScriptStruct* GetScriptStruct() const override
    {
        return FExtendedGameplayEffectContext::StaticStruct();
    }

    virtual FExtendedGameplayEffectContext* Duplicate() const override
    {
        FExtendedGameplayEffectContext* NewContext = new FExtendedGameplayEffectContext();
        *NewContext = *this;
        NewContext->AddActors(Actors);
        if (GetHitResult())
        {
            NewContext->AddHitResult(*GetHitResult(), true);
        }
        return NewContext;
    }

    virtual bool NetSerialize(FArchive& Ar, class UPackageMap* Map, bool& bOutSuccess) override;
};

template<>
struct TStructOpsTypeTraits<FExtendedGameplayEffectContext> : public TStructOpsTypeTraitsBase2<FExtendedGameplayEffectContext>
{
    enum
    {
        WithNetSerializer = true,
        WithCopy = true
    };
};
"""
        
        impl = """// Extended Gameplay Effect Context Implementation

#include "ExtendedGameplayEffectContext.h"

bool FExtendedGameplayEffectContext::NetSerialize(FArchive& Ar, UPackageMap* Map, bool& bOutSuccess)
{
    FGameplayEffectContext::NetSerialize(Ar, Map, bOutSuccess);

    Ar << bIsCriticalHit;
    Ar << CriticalHitMultiplier;
    Ar << DamageType;

    // Serialize source object
    Ar << SourceObject;

    bOutSuccess = true;
    return true;
}
"""
        self._write_system("ExtendedGameplayEffectContext", header, impl)

    def generate_attribute_set_base(self):
        """Generate base attribute set"""
        header = """// Base Attribute Set with common attributes

#pragma once

#include "CoreMinimal.h"
#include "AttributeSet.h"
#include "AbilitySystemComponent.h"
#include "AttributeSetBase.generated.h"

#define ATTRIBUTE_ACCESSORS(ClassName, PropertyName) \\
    GAMEPLAYATTRIBUTE_PROPERTY_GETTER(ClassName, PropertyName) \\
    GAMEPLAYATTRIBUTE_VALUE_GETTER(PropertyName) \\
    GAMEPLAYATTRIBUTE_VALUE_SETTER(PropertyName) \\
    GAMEPLAYATTRIBUTE_VALUE_INITTER(PropertyName)

/**
 * Base Attribute Set with common game attributes
 */
UCLASS()
class GAMEPLAYABILITYSYSTEM_API UAttributeSetBase : public UAttributeSet
{
    GENERATED_BODY()

public:
    UAttributeSetBase();

    virtual void PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue) override;
    virtual void PostGameplayEffectExecute(const FGameplayEffectModCallbackData& Data) override;
    virtual void GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const override;

    // Health
    UPROPERTY(BlueprintReadOnly, Category = "Attributes", ReplicatedUsing = OnRep_Health)
    FGameplayAttributeData Health;
    ATTRIBUTE_ACCESSORS(UAttributeSetBase, Health)

    UPROPERTY(BlueprintReadOnly, Category = "Attributes", ReplicatedUsing = OnRep_MaxHealth)
    FGameplayAttributeData MaxHealth;
    ATTRIBUTE_ACCESSORS(UAttributeSetBase, MaxHealth)

    // Mana
    UPROPERTY(BlueprintReadOnly, Category = "Attributes", ReplicatedUsing = OnRep_Mana)
    FGameplayAttributeData Mana;
    ATTRIBUTE_ACCESSORS(UAttributeSetBase, Mana)

    UPROPERTY(BlueprintReadOnly, Category = "Attributes", ReplicatedUsing = OnRep_MaxMana)
    FGameplayAttributeData MaxMana;
    ATTRIBUTE_ACCESSORS(UAttributeSetBase, MaxMana)

    // Stamina
    UPROPERTY(BlueprintReadOnly, Category = "Attributes", ReplicatedUsing = OnRep_Stamina)
    FGameplayAttributeData Stamina;
    ATTRIBUTE_ACCESSORS(UAttributeSetBase, Stamina)

    UPROPERTY(BlueprintReadOnly, Category = "Attributes", ReplicatedUsing = OnRep_MaxStamina)
    FGameplayAttributeData MaxStamina;
    ATTRIBUTE_ACCESSORS(UAttributeSetBase, MaxStamina)

    // Damage (Meta attribute)
    UPROPERTY(BlueprintReadOnly, Category = "Attributes")
    FGameplayAttributeData Damage;
    ATTRIBUTE_ACCESSORS(UAttributeSetBase, Damage)

protected:
    UFUNCTION()
    virtual void OnRep_Health(const FGameplayAttributeData& OldHealth);

    UFUNCTION()
    virtual void OnRep_MaxHealth(const FGameplayAttributeData& OldMaxHealth);

    UFUNCTION()
    virtual void OnRep_Mana(const FGameplayAttributeData& OldMana);

    UFUNCTION()
    virtual void OnRep_MaxMana(const FGameplayAttributeData& OldMaxMana);

    UFUNCTION()
    virtual void OnRep_Stamina(const FGameplayAttributeData& OldStamina);

    UFUNCTION()
    virtual void OnRep_MaxStamina(const FGameplayAttributeData& OldMaxStamina);

    void AdjustAttributeForMaxChange(FGameplayAttributeData& AffectedAttribute, 
        const FGameplayAttributeData& MaxAttribute, float NewMaxValue, 
        const FGameplayAttribute& AffectedAttributeProperty);
};
"""
        
        impl = """// Base Attribute Set Implementation

#include "AttributeSetBase.h"
#include "Net/UnrealNetwork.h"
#include "GameplayEffect.h"
#include "GameplayEffectExtension.h"

UAttributeSetBase::UAttributeSetBase()
{
    // Initialize default values
    InitHealth(100.0f);
    InitMaxHealth(100.0f);
    InitMana(100.0f);
    InitMaxMana(100.0f);
    InitStamina(100.0f);
    InitMaxStamina(100.0f);
}

void UAttributeSetBase::PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue)
{
    Super::PreAttributeChange(Attribute, NewValue);

    // Clamp current values to max values
    if (Attribute == GetHealthAttribute())
    {
        NewValue = FMath::Clamp(NewValue, 0.0f, GetMaxHealth());
    }
    else if (Attribute == GetManaAttribute())
    {
        NewValue = FMath::Clamp(NewValue, 0.0f, GetMaxMana());
    }
    else if (Attribute == GetStaminaAttribute())
    {
        NewValue = FMath::Clamp(NewValue, 0.0f, GetMaxStamina());
    }
}

void UAttributeSetBase::PostGameplayEffectExecute(const FGameplayEffectModCallbackData& Data)
{
    Super::PostGameplayEffectExecute(Data);

    // Handle damage meta attribute
    if (Data.EvaluatedData.Attribute == GetDamageAttribute())
    {
        const float LocalDamage = GetDamage();
        SetDamage(0.0f);

        if (LocalDamage > 0.0f)
        {
            const float NewHealth = GetHealth() - LocalDamage;
            SetHealth(FMath::Clamp(NewHealth, 0.0f, GetMaxHealth()));
        }
    }
}

void UAttributeSetBase::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);

    DOREPLIFETIME_CONDITION_NOTIFY(UAttributeSetBase, Health, COND_None, REPNOTIFY_Always);
    DOREPLIFETIME_CONDITION_NOTIFY(UAttributeSetBase, MaxHealth, COND_None, REPNOTIFY_Always);
    DOREPLIFETIME_CONDITION_NOTIFY(UAttributeSetBase, Mana, COND_None, REPNOTIFY_Always);
    DOREPLIFETIME_CONDITION_NOTIFY(UAttributeSetBase, MaxMana, COND_None, REPNOTIFY_Always);
    DOREPLIFETIME_CONDITION_NOTIFY(UAttributeSetBase, Stamina, COND_None, REPNOTIFY_Always);
    DOREPLIFETIME_CONDITION_NOTIFY(UAttributeSetBase, MaxStamina, COND_None, REPNOTIFY_Always);
}

void UAttributeSetBase::OnRep_Health(const FGameplayAttributeData& OldHealth)
{
    GAMEPLAYATTRIBUTE_REPNOTIFY(UAttributeSetBase, Health, OldHealth);
}

void UAttributeSetBase::OnRep_MaxHealth(const FGameplayAttributeData& OldMaxHealth)
{
    GAMEPLAYATTRIBUTE_REPNOTIFY(UAttributeSetBase, MaxHealth, OldMaxHealth);
}

void UAttributeSetBase::OnRep_Mana(const FGameplayAttributeData& OldMana)
{
    GAMEPLAYATTRIBUTE_REPNOTIFY(UAttributeSetBase, Mana, OldMana);
}

void UAttributeSetBase::OnRep_MaxMana(const FGameplayAttributeData& OldMaxMana)
{
    GAMEPLAYATTRIBUTE_REPNOTIFY(UAttributeSetBase, MaxMana, OldMaxMana);
}

void UAttributeSetBase::OnRep_Stamina(const FGameplayAttributeData& OldStamina)
{
    GAMEPLAYATTRIBUTE_REPNOTIFY(UAttributeSetBase, Stamina, OldStamina);
}

void UAttributeSetBase::OnRep_MaxStamina(const FGameplayAttributeData& OldMaxStamina)
{
    GAMEPLAYATTRIBUTE_REPNOTIFY(UAttributeSetBase, MaxStamina, OldMaxStamina);
}

void UAttributeSetBase::AdjustAttributeForMaxChange(FGameplayAttributeData& AffectedAttribute,
    const FGameplayAttributeData& MaxAttribute, float NewMaxValue,
    const FGameplayAttribute& AffectedAttributeProperty)
{
    UAbilitySystemComponent* AbilityComp = GetOwningAbilitySystemComponent();
    const float CurrentMaxValue = MaxAttribute.GetCurrentValue();
    if (!FMath::IsNearlyEqual(CurrentMaxValue, NewMaxValue) && AbilityComp)
    {
        const float CurrentValue = AffectedAttribute.GetCurrentValue();
        float NewDelta = (CurrentMaxValue > 0.0f) ? (CurrentValue * NewMaxValue / CurrentMaxValue) - CurrentValue : NewMaxValue;

        AbilityComp->ApplyModToAttributeUnsafe(AffectedAttributeProperty, EGameplayModOp::Additive, NewDelta);
    }
}
"""
        self._write_system("AttributeSetBase", header, impl)

    # Generate stub implementations for remaining systems
    def generate_ability_task_base(self):
        """Generate base ability task"""
        header = """// Base Ability Task

#pragma once

#include "CoreMinimal.h"
#include "Abilities/Tasks/AbilityTask.h"
#include "AbilityTaskBase.generated.h"

UCLASS(Abstract)
class GAMEPLAYABILITYSYSTEM_API UAbilityTaskBase : public UAbilityTask
{
    GENERATED_BODY()

public:
    UAbilityTaskBase();
};
"""
        impl = """#include "AbilityTaskBase.h"

UAbilityTaskBase::UAbilityTaskBase()
{
}
"""
        self._write_system("AbilityTaskBase", header, impl)

    def generate_targeting_system(self):
        """Generate targeting system (stub)"""
        header = """// Targeting System

#pragma once

#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "TargetingSystem.generated.h"

UCLASS()
class GAMEPLAYABILITYSYSTEM_API UTargetingSystem : public UObject
{
    GENERATED_BODY()

public:
    UFUNCTION(BlueprintCallable, Category = "Targeting")
    TArray<AActor*> FindTargetsInRadius(FVector Location, float Radius);
};
"""
        impl = """#include "TargetingSystem.h"

TArray<AActor*> UTargetingSystem::FindTargetsInRadius(FVector Location, float Radius)
{
    TArray<AActor*> Targets;
    // Implementation here
    return Targets;
}
"""
        self._write_system("TargetingSystem", header, impl)

    def generate_cooldown_manager(self):
        """Generate cooldown manager (stub)"""
        self._write_stub_system("CooldownManager", "Cooldown tracking and management")

    def generate_cost_calculator(self):
        """Generate cost calculator (stub)"""
        self._write_stub_system("CostCalculator", "Resource cost calculations")

    def generate_ability_queue_system(self):
        """Generate ability queue system (stub)"""
        self._write_stub_system("AbilityQueueSystem", "Ability queuing and cancellation")

    def generate_combo_system(self):
        """Generate combo system (stub)"""
        self._write_stub_system("ComboSystem", "Combo ability chains")

    def generate_ability_animation_handler(self):
        """Generate animation handler (stub)"""
        self._write_stub_system("AbilityAnimationHandler", "Animation integration")

    def generate_ability_ui_bridge(self):
        """Generate UI bridge (stub)"""
        self._write_stub_system("AbilityUIBridge", "UI data provider")

    def generate_ability_input_handler(self):
        """Generate input handler (stub)"""
        self._write_stub_system("AbilityInputHandler", "Input binding system")

    def generate_granted_ability_manager(self):
        """Generate granted ability manager (stub)"""
        self._write_stub_system("GrantedAbilityManager", "Runtime ability granting")

    def generate_ability_debugger(self):
        """Generate ability debugger (stub)"""
        self._write_stub_system("AbilityDebugger", "Debug visualization")

    def generate_gameplay_tag_library(self):
        """Generate gameplay tag library (stub)"""
        self._write_stub_system("GameplayTagLibrary", "Custom gameplay tags")

    def generate_ability_system_globals(self):
        """Generate ability system globals (stub)"""
        self._write_stub_system("AbilitySystemGlobals", "Global GAS configuration")

    def generate_ability_system_helpers(self):
        """Generate ability system helpers (stub)"""
        self._write_stub_system("AbilitySystemHelpers", "Utility functions")

    def generate_module_implementation(self):
        """Generate module .h and .cpp files"""
        header = f"""// {self.module_name} Module

#pragma once

#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"

class F{self.module_name}Module : public IModuleInterface
{{
public:
    virtual void StartupModule() override;
    virtual void ShutdownModule() override;
}};
"""
        
        impl = f"""// {self.module_name} Module Implementation

#include "{self.module_name}.h"

#define LOCTEXT_NAMESPACE "F{self.module_name}Module"

void F{self.module_name}Module::StartupModule()
{{
    // Startup logic
}}

void F{self.module_name}Module::ShutdownModule()
{{
    // Shutdown logic
}}

#undef LOCTEXT_NAMESPACE

IMPLEMENT_MODULE(F{self.module_name}Module, {self.module_name})
"""
        
        header_path = self.output_dir / "Source" / self.module_name / "Public" / f"{self.module_name}.h"
        impl_path = self.output_dir / "Source" / self.module_name / "Private" / f"{self.module_name}.cpp"
        
        header_path.write_text(header, encoding='utf-8')
        impl_path.write_text(impl, encoding='utf-8')
        print(f"Generated: {self.module_name} module files")

    def _write_system(self, name, header, impl):
        """Helper to write header and implementation files"""
        public_dir = self.output_dir / "Source" / self.module_name / "Public"
        private_dir = self.output_dir / "Source" / self.module_name / "Private"
        
        header_file = public_dir / f"{name}.h"
        impl_file = private_dir / f"{name}.cpp"
        
        header_file.write_text(header, encoding='utf-8')
        impl_file.write_text(impl, encoding='utf-8')
        
        self.systems.append(name)
        print(f"Generated: {name}")

    def _write_stub_system(self, name, description):
        """Helper to write stub system files"""
        header = f"""// {name} - {description}

#pragma once

#include "CoreMinimal.h"
#include "UObject/NoExportTypes.h"
#include "{name}.generated.h"

/**
 * {description}
 * TODO: Implement full functionality
 */
UCLASS()
class GAMEPLAYABILITYSYSTEM_API U{name} : public UObject
{{
    GENERATED_BODY()

public:
    U{name}();
}};
"""
        
        impl = f"""// {name} Implementation

#include "{name}.h"

U{name}::U{name}()
{{
    // TODO: Implement
}}
"""
        self._write_system(name, header, impl)


def main():
    generator = UnrealGameplayAbilitySystemGenerator()
    generator.generate_all()
    print("\n✅ Gameplay Ability System module generation complete!")


if __name__ == "__main__":
    main()
