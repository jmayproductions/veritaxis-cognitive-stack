# 🎮 Unreal Agent - Integration Guide

**Version:** 1.0.0  
**Target:** Unreal Engine 5.3+

---

## 🎯 Overview

This guide shows how to integrate multiple Unreal Agent modules for a complete game project.

---

## 📋 Prerequisites

1. **Unreal Engine 5.3+** (5.4 recommended)
2. **Visual Studio 2022** with C++ development tools
3. **Python 3.8+** (for code generation)
4. **Git** (optional, for version control)

---

## 🚀 Step-by-Step Integration

### Phase 1: Core Infrastructure (Day 1)

**1. Generate Core Infrastructure**

```bash
cd unreal_core_infrastructure
python BUILD_COMPLETE.py
```

**2. Install as Plugin**

Copy generated plugin to your project:
```
Generated_CoreInfrastructure_Plugin/ → YourProject/Plugins/CoreInfrastructure/
```

**3. Rebuild Project**

- Right-click YourProject.uproject → "Generate Visual Studio project files"
- Open YourProject.sln in Visual Studio
- Build Solution (Ctrl+Shift+B)

**4. Enable Plugin**

- Open Unreal Editor
- Edit → Plugins
- Search "Core Infrastructure"
- Check "Enabled", restart editor

**5. Initialize Systems**

Create custom GameInstance class:

```cpp
// MyGameInstance.h
#pragma once

#include "CoreMinimal.h"
#include "Engine/GameInstance.h"
#include "MyGameInstance.generated.h"

UCLASS()
class YOURPROJECT_API UMyGameInstance : public UGameInstance
{
    GENERATED_BODY()
    
public:
    virtual void Init() override;
};

// MyGameInstance.cpp
#include "MyGameInstance.h"
#include "EventBusSubsystem.h"
#include "ServiceLocator.h"

void UMyGameInstance::Init()
{
    Super::Init();
    
    // Core systems auto-initialize via subsystem framework
    UEventBusSubsystem* EventBus = GetSubsystem<UEventBusSubsystem>();
    UServiceLocator* ServiceLocator = GetSubsystem<UServiceLocator>();
    
    UE_LOG(LogTemp, Log, TEXT("Core Infrastructure Initialized"));
}
```

Set in Project Settings → Maps & Modes → Game Instance Class

---

### Phase 2: Gameplay Ability System (Week 1)

**1. Generate GAS Module**

```bash
cd unreal_gameplay_ability_system
python BUILD_COMPLETE.py
```

**2. Install Plugin**

```
Generated_GAS_Plugin/ → YourProject/Plugins/GameplayAbilitySystem/
```

**3. Update Build Dependencies**

In YourProject.Build.cs:

```csharp
PublicDependencyModuleNames.AddRange(new string[] { 
    "Core", 
    "CoreUObject", 
    "Engine",
    "GameplayAbilities",
    "GameplayTags",
    "GameplayTasks"
});
```

**4. Add Ability System to Character**

```cpp
// MyCharacter.h
#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "AbilitySystemInterface.h"
#include "MyCharacter.generated.h"

UCLASS()
class YOURPROJECT_API AMyCharacter : public ACharacter, public IAbilitySystemInterface
{
    GENERATED_BODY()
    
public:
    AMyCharacter();
    
    // IAbilitySystemInterface
    virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;
    
protected:
    virtual void BeginPlay() override;
    
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Abilities")
    class UAbilitySystemComponent* AbilitySystemComponent;
    
    UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Abilities")
    class UAttributeSet* AttributeSet;
    
    UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = "Abilities")
    TArray<TSubclassOf<class UGameplayAbility>> DefaultAbilities;
    
private:
    void InitializeAbilitySystem();
    void GiveDefaultAbilities();
};

// MyCharacter.cpp
#include "MyCharacter.h"
#include "AbilitySystemComponent.h"
#include "AttributeSet.h"

AMyCharacter::AMyCharacter()
{
    AbilitySystemComponent = CreateDefaultSubobject<UAbilitySystemComponent>(TEXT("AbilitySystemComponent"));
    AttributeSet = CreateDefaultSubobject<UAttributeSet>(TEXT("AttributeSet"));
}

void AMyCharacter::BeginPlay()
{
    Super::BeginPlay();
    InitializeAbilitySystem();
    GiveDefaultAbilities();
}

UAbilitySystemComponent* AMyCharacter::GetAbilitySystemComponent() const
{
    return AbilitySystemComponent;
}

void AMyCharacter::InitializeAbilitySystem()
{
    if (AbilitySystemComponent)
    {
        AbilitySystemComponent->InitAbilityActorInfo(this, this);
    }
}

void AMyCharacter::GiveDefaultAbilities()
{
    if (!HasAuthority() || !AbilitySystemComponent)
    {
        return;
    }
    
    for (TSubclassOf<UGameplayAbility>& AbilityClass : DefaultAbilities)
    {
        if (AbilityClass)
        {
            AbilitySystemComponent->GiveAbility(
                FGameplayAbilitySpec(AbilityClass, 1, INDEX_NONE, this)
            );
        }
    }
}
```

---

### Phase 3: Gameplay Systems (Week 1-2)

**Install Multiple Modules:**
- unreal_inventory (Module #207)
- unreal_combat (Module #208)
- unreal_quest_system (Module #209)
- unreal_save_system (Module #212)

**Integration Example:**

```cpp
// GameplayManager.cpp
void AMyGameMode::BeginPlay()
{
    Super::BeginPlay();
    
    // Get subsystems
    UEventBusSubsystem* EventBus = GetGameInstance()->GetSubsystem<UEventBusSubsystem>();
    UServiceLocator* ServiceLocator = GetGameInstance()->GetSubsystem<UServiceLocator>();
    
    // Create and register services
    UInventoryService* InventoryService = NewObject<UInventoryService>(this);
    ServiceLocator->RegisterService(UInventoryService::StaticClass(), InventoryService);
    
    UQuestService* QuestService = NewObject<UQuestService>(this);
    ServiceLocator->RegisterService(UQuestService::StaticClass(), QuestService);
    
    // Subscribe to events
    // Event handling would be done via delegates
}
```

**Cross-System Events:**

```cpp
// When player picks up item
void AMyCharacter::OnItemPickedUp(FItemData ItemData)
{
    // Add to inventory
    UInventoryComponent* Inventory = GetComponentByClass<UInventoryComponent>();
    Inventory->AddItem(ItemData);
    
    // Publish event
    UEventBusSubsystem* EventBus = GetGameInstance()->GetSubsystem<UEventBusSubsystem>();
    FGameplayTag EventTag = FGameplayTag::RequestGameplayTag("Game.Event.ItemAcquired");
    EventBus->PublishEvent(EventTag, this, ItemData.ItemID.ToString());
    
    // Check quest objectives
    UQuestSubsystem* QuestSystem = GetWorld()->GetSubsystem<UQuestSubsystem>();
    QuestSystem->UpdateObjective("collect_items", 1);
}
```

---

### Phase 4: Multiplayer (Week 2-3)

**Install Networking Modules:**
- unreal_multiplayer_core (#227)
- unreal_replication (#228)
- unreal_dedicated_server (#229)

**Setup Replication:**

```cpp
// In Character class
void AMyCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    
    // Replicate health
    DOREPLIFETIME(AMyCharacter, Health);
    
    // Replicate conditionally
    DOREPLIFETIME_CONDITION(AMyCharacter, Ammo, COND_OwnerOnly);
}

// Server RPC for abilities
UFUNCTION(Server, Reliable, WithValidation)
void ServerActivateAbility(FGameplayTag AbilityTag);

void AMyCharacter::ServerActivateAbility_Implementation(FGameplayTag AbilityTag)
{
    if (AbilitySystemComponent)
    {
        FGameplayTagContainer Tags;
        Tags.AddTag(AbilityTag);
        AbilitySystemComponent->TryActivateAbilitiesByTag(Tags);
    }
}

bool AMyCharacter::ServerActivateAbility_Validate(FGameplayTag AbilityTag)
{
    return AbilityTag.IsValid();
}

// Multicast for effects
UFUNCTION(NetMulticast, Reliable)
void MulticastPlayHitEffect(FVector Location);

void AMyCharacter::MulticastPlayHitEffect_Implementation(FVector Location)
{
    // Play effect on all clients
    if (HitEffect)
    {
        UNiagaraFunctionLibrary::SpawnSystemAtLocation(
            GetWorld(), HitEffect, Location
        );
    }
}
```

---

### Phase 5: VFX & Graphics (Week 3)

**Install Graphics Modules:**
- unreal_niagara_vfx (#214)
- unreal_materials (#215)

**Integrate VFX:**

```cpp
// VFXManager integration
void AMyCharacter::PlayAbilityEffect(FGameplayTag EffectTag)
{
    UVFXManagerSubsystem* VFXManager = GetWorld()->GetSubsystem<UVFXManagerSubsystem>();
    
    if (VFXManager)
    {
        VFXManager->SpawnEffect(EffectTag, GetActorLocation(), GetActorRotation());
    }
}

// Pooled VFX through ObjectPoolSubsystem
UObjectPoolSubsystem* Pool = GetWorld()->GetSubsystem<UObjectPoolSubsystem>();
AActor* Effect = Pool->Acquire(AMyVFXActor::StaticClass(), Location, Rotation);
```

---

### Phase 6: UI & Analytics (Week 3-4)

**Install Modules:**
- unreal_ui_system (#213)
- unreal_analytics (#241)
- unreal_localization (#240)

**UI Integration:**

```cpp
// HUD setup
UCLASS()
class AMyHUD : public AHUD
{
    GENERATED_BODY()
    
protected:
    virtual void BeginPlay() override;
    
    UPROPERTY(EditDefaultsOnly, Category = "UI")
    TSubclassOf<class UUserWidget> HUDWidgetClass;
    
    UPROPERTY()
    class UUserWidget* HUDWidget;
};

void AMyHUD::BeginPlay()
{
    Super::BeginPlay();
    
    if (HUDWidgetClass)
    {
        HUDWidget = CreateWidget<UUserWidget>(GetWorld(), HUDWidgetClass);
        HUDWidget->AddToViewport();
    }
}
```

**Analytics Integration:**

```cpp
// Track player events
void AMyCharacter::OnLevelComplete(int32 Level, float CompletionTime)
{
    UAnalyticsSubsystem* Analytics = GetGameInstance()->GetSubsystem<UAnalyticsSubsystem>();
    
    TArray<FAnalyticsEventAttribute> Attributes;
    Attributes.Add(FAnalyticsEventAttribute(TEXT("Level"), Level));
    Attributes.Add(FAnalyticsEventAttribute(TEXT("Time"), CompletionTime));
    
    Analytics->RecordEvent(TEXT("LevelComplete"), Attributes);
}
```

---

## 🔄 Event Flow Example

```
Player Activates Ability
    ↓
Character → ServerActivateAbility (RPC)
    ↓
Server → AbilitySystemComponent.TryActivateAbility()
    ↓
Ability → ApplyGameplayEffect (Damage)
    ↓
Target → TakeDamage()
    ↓
├─→ EventBus: Publish "Game.Event.DamageTaken"
├─→ QuestSystem: UpdateObjective("deal_damage")
├─→ Analytics: RecordEvent("DamageDealt")
├─→ VFXManager: SpawnEffect("HitEffect")
└─→ UI: UpdateHealthBar()
```

---

## 📊 Data Flow Example

```
Player Data
    ↓
Attribute Set (GAS) → Replicates to clients
    ↓
SaveGameSubsystem → Serializes
    ↓
Local Storage / Cloud Save → Persists
    ↓
Analytics → Tracks progression
```

---

## 🎯 Common Integration Patterns

### 1. Subsystem Access
```cpp
// Get subsystem
auto* QuestSystem = GetWorld()->GetSubsystem<UQuestSubsystem>();

// Use subsystem
if (QuestSystem)
{
    QuestSystem->StartQuest("MainQuest_01");
}
```

### 2. Component Communication
```cpp
// Find component
UInventoryComponent* Inventory = GetComponentByClass<UInventoryComponent>();

// Or cache it
if (!CachedInventory)
{
    CachedInventory = GetComponentByClass<UInventoryComponent>();
}
```

### 3. Event-Driven Updates
```cpp
// Bind to component delegates
InventoryComponent->OnItemAdded.AddDynamic(this, &AMyCharacter::HandleItemAdded);
CombatComponent->OnDamageTaken.AddDynamic(this, &AMyCharacter::HandleDamageTaken);
```

---

## ✅ Integration Checklist

### Core
- [ ] Core Infrastructure plugin enabled
- [ ] Event Bus initialized
- [ ] Service Locator configured
- [ ] Object pooling setup

### Gameplay
- [ ] GAS integrated
- [ ] Inventory system working
- [ ] Combat system tested
- [ ] Quest system functional
- [ ] Save/Load working

### Multiplayer (if applicable)
- [ ] Replication working
- [ ] RPCs validated
- [ ] Lag compensation tested
- [ ] Dedicated server setup

### Content
- [ ] Gameplay Tags defined
- [ ] Data Assets created
- [ ] Localization configured
- [ ] UI implemented

---

## 🚀 Launch Checklist

- [ ] All systems integrated and tested
- [ ] Multiplayer tested (if applicable)
- [ ] Performance profiled and optimized
- [ ] All platforms build successfully
- [ ] Shipping build tested
- [ ] Analytics configured
- [ ] Save system tested thoroughly
- [ ] UI fully functional
- [ ] Localization complete

---

## 📞 Support

For integration issues:

1. Check module README files
2. Review QUICK_REFERENCE.md
3. Run validation: `python unreal_suite_validation.py`
4. Check Unreal Engine logs
5. Use Visual Studio debugger

---

**Unreal Agent System v1.0.0**  
**Complete Integration Guide**
