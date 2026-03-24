# 🎮 Unreal Agent - Quick Reference

**Version:** 1.0.0  
**Target:** Unreal Engine 5.3+

---

## 📋 Module Quick Lookup

| Need | Module | Key Systems |
|------|--------|-------------|
| **Events** | unreal_core_infrastructure | EventBusSubsystem |
| **DI Container** | unreal_core_infrastructure | ServiceLocator |
| **Object Pooling** | unreal_core_infrastructure | ObjectPoolSubsystem |
| **Abilities** | unreal_gameplay_ability_system | GameplayAbility, AttributeSet, GameplayEffect |
| **Inventory** | unreal_inventory | InventoryComponent, ItemDefinition |
| **Combat** | unreal_combat | CombatComponent, DamageSystem |
| **Quests** | unreal_quest_system | QuestManager, QuestObjective |
| **Dialogue** | unreal_dialogue | DialogueComponent, ConversationTree |
| **AI** | unreal_ai_behavior | AIController, BehaviorTree, EQS |
| **Save/Load** | unreal_save_system | SaveGameSubsystem, SaveData |
| **UI** | unreal_ui_system | HUDWidget, MenuSystem |
| **VFX** | unreal_niagara_vfx | NiagaraComponent, VFXManager |
| **Materials** | unreal_materials | MaterialInstanceManager, MaterialParameters |
| **Animation** | unreal_animation_system | AnimInstance, AnimNotify |
| **Control Rig** | unreal_control_rig | ControlRigComponent, IKSolver |
| **Multiplayer** | unreal_multiplayer_core | ReplicationComponent, NetworkManager |
| **Server** | unreal_dedicated_server | ServerSubsystem, SessionManager |
| **Online** | unreal_online_subsystem | OnlineSubsystem, Matchmaking |
| **Blueprints** | unreal_blueprint_libraries | GameplayFunctionLibrary |
| **Data Assets** | unreal_data_assets | PrimaryDataAsset, AssetManager |
| **Localization** | unreal_localization | LocalizationManager, TextTable |
| **Analytics** | unreal_analytics | AnalyticsSubsystem, EventTracker |
| **Security** | unreal_security | AntiCheatSubsystem, ValidationManager |
| **Performance** | unreal_performance | ProfilerSubsystem, OptimizationManager |

---

## 💻 Common Code Snippets

### 1. Event Bus (Publish/Subscribe)

```cpp
// Publish event
UEventBusSubsystem* EventBus = GetGameInstance()->GetSubsystem<UEventBusSubsystem>();
FGameplayTag EventTag = FGameplayTag::RequestGameplayTag("Game.Event.PlayerDied");
EventBus->PublishEvent(EventTag, PlayerActor, "Reason: Fall Damage");

// Subscribe (Blueprint or C++)
// In Blueprint: Bind to OnGameEvent delegate
// In C++: Implement delegate binding
```

### 2. Service Locator (DI Container)

```cpp
// Register service at startup
UServiceLocator* Locator = GetGameInstance()->GetSubsystem<UServiceLocator>();
UInventoryService* InventoryService = NewObject<UInventoryService>(this);
Locator->RegisterService(UInventoryService::StaticClass(), InventoryService);

// Resolve service anywhere
UInventoryService* Inventory = Locator->GetService<UInventoryService>();
if (Inventory)
{
    Inventory->AddItem(ItemData);
}
```

### 3. Object Pooling

```cpp
// Create pool
UObjectPoolSubsystem* Pool = GetWorld()->GetSubsystem<UObjectPoolSubsystem>();
Pool->CreatePool(AProjectile::StaticClass(), 100);

// Acquire from pool
AActor* Projectile = Pool->Acquire(AProjectile::StaticClass(), MuzzleLocation, MuzzleRotation);

// Return to pool when done
Pool->Release(Projectile);
```

### 4. Gameplay Ability System

```cpp
// Give ability to character
UAbilitySystemComponent* ASC = GetAbilitySystemComponent();
ASC->GiveAbility(FGameplayAbilitySpec(AbilityClass, 1, INDEX_NONE, this));

// Activate ability by tag
FGameplayTagContainer AbilityTags;
AbilityTags.AddTag(FGameplayTag::RequestGameplayTag("Ability.Attack.Melee"));
ASC->TryActivateAbilitiesByTag(AbilityTags);

// Apply gameplay effect
FGameplayEffectContextHandle Context = ASC->MakeEffectContext();
FGameplayEffectSpecHandle SpecHandle = ASC->MakeOutgoingSpec(EffectClass, 1.0f, Context);
ASC->ApplyGameplayEffectSpecToSelf(*SpecHandle.Data.Get());
```

### 5. Inventory System

```cpp
// Add item to inventory
UInventoryComponent* Inventory = GetComponentByClass<UInventoryComponent>();
FItemData ItemData;
ItemData.ItemID = "sword_legendary";
ItemData.Quantity = 1;
Inventory->AddItem(ItemData);

// Equip item
Inventory->EquipItem(ItemData, EEquipmentSlot::MainHand);

// Check if has item
bool bHasItem = Inventory->HasItem("sword_legendary", 1);
```

### 6. Combat System

```cpp
// Apply damage
UCombatComponent* Combat = Target->GetComponentByClass<UCombatComponent>();
FDamageInfo DamageInfo;
DamageInfo.Amount = 50.0f;
DamageInfo.DamageType = EDamageType::Physical;
DamageInfo.Instigator = this;
Combat->ApplyDamage(DamageInfo);

// Register damage handler
Combat->OnDamageTaken.AddDynamic(this, &AMyCharacter::HandleDamageTaken);
```

### 7. Quest System

```cpp
// Start quest
UQuestSubsystem* QuestSystem = GetWorld()->GetSubsystem<UQuestSubsystem>();
QuestSystem->StartQuest("main_quest_01");

// Update objective
QuestSystem->UpdateObjective("kill_enemies", 1);

// Complete quest
QuestSystem->CompleteQuest("main_quest_01");

// Check quest status
bool bIsActive = QuestSystem->IsQuestActive("main_quest_01");
```

### 8. Save/Load System

```cpp
// Save game
USaveGameSubsystem* SaveSystem = GetGameInstance()->GetSubsystem<USaveGameSubsystem>();
USaveData* SaveData = SaveSystem->CreateSaveData();
SaveData->PlayerName = "Hero";
SaveData->PlayerLevel = 10;
SaveSystem->SaveGame(SaveData, 0); // Slot 0

// Load game
USaveData* LoadedData = SaveSystem->LoadGame(0);
if (LoadedData)
{
    FString PlayerName = LoadedData->PlayerName;
    int32 Level = LoadedData->PlayerLevel;
}
```

### 9. Multiplayer Replication

```cpp
// Replicated property
UPROPERTY(Replicated, BlueprintReadOnly)
int32 Health;

// Implement GetLifetimeReplicatedProps
void AMyCharacter::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
    Super::GetLifetimeReplicatedProps(OutLifetimeProps);
    DOREPLIFETIME(AMyCharacter, Health);
}

// Server RPC
UFUNCTION(Server, Reliable, WithValidation)
void ServerTakeDamage(float Damage);

void AMyCharacter::ServerTakeDamage_Implementation(float Damage)
{
    Health -= Damage;
}

bool AMyCharacter::ServerTakeDamage_Validate(float Damage)
{
    return Damage > 0.0f && Damage < 1000.0f;
}

// Multicast RPC
UFUNCTION(NetMulticast, Reliable)
void MulticastPlayEffect(FVector Location);

void AMyCharacter::MulticastPlayEffect_Implementation(FVector Location)
{
    // Play effect on all clients
    UGameplayStatics::SpawnEmitterAtLocation(GetWorld(), EffectTemplate, Location);
}
```

### 10. Niagara VFX

```cpp
// Spawn VFX
UNiagaraComponent* VFXComponent = UNiagaraFunctionLibrary::SpawnSystemAtLocation(
    GetWorld(),
    NiagaraSystem,
    Location,
    FRotator::ZeroRotator,
    FVector(1.0f),
    true,
    true,
    ENCPoolMethod::AutoRelease
);

// Set parameter
VFXComponent->SetVariableLinearColor("Color", FLinearColor::Red);
VFXComponent->SetVariableFloat("Intensity", 10.0f);
```

---

## 📁 File Structure

```
YourProject/
├── Source/
│   └── YourProject/
│       ├── Core/
│       │   ├── EventBusSubsystem.h/cpp
│       │   └── ServiceLocator.h/cpp
│       ├── Gameplay/
│       │   ├── InventoryComponent.h/cpp
│       │   └── CombatComponent.h/cpp
│       └── YourProject.Build.cs
├── Plugins/
│   ├── CoreInfrastructure/
│   ├── GameplayAbilitySystem/
│   └── MultplayerCore/
├── Content/
│   ├── Blueprints/
│   ├── UI/
│   └── Data/
└── Config/
    ├── DefaultEngine.ini
    ├── DefaultGame.ini
    └── DefaultGameplayTags.ini
```

---

## ⚡ Performance Tips

### 1. Use Object Pooling
Avoid spawning/destroying actors frequently. Use ObjectPoolSubsystem for projectiles, effects, pickups.

### 2. Optimize Replication
Only replicate what's necessary. Use relevancy, conditional replication, and replicate on change.

### 3. Cache Component References
```cpp
// Bad
GetComponentByClass<UInventoryComponent>()->AddItem(Item);

// Good
if (!CachedInventory)
{
    CachedInventory = GetComponentByClass<UInventoryComponent>();
}
CachedInventory->AddItem(Item);
```

### 4. Use Subsystems
Avoid singleton patterns. Use Engine/GameInstance/World subsystems for global state.

### 5. Profile Often
Use Unreal Insights, stat commands, and profiling tools to identify bottlenecks.

---

## 🛡️ Security Checklist

- [ ] **Input Validation** - Validate all player input on server
- [ ] **RPC Validation** - Implement _Validate() for all Server RPCs
- [ ] **Authority Checks** - Check HasAuthority() before modifying replicated state
- [ ] **Cheat Protection** - Use AntiCheatSubsystem for value monitoring
- [ ] **Rate Limiting** - Limit RPC frequency to prevent spam

---

## 🚀 Pre-Launch Checklist

### Development
- [ ] All modules integrated
- [ ] Core systems initialized
- [ ] Gameplay systems tested
- [ ] Multiplayer tested (if applicable)

### Content
- [ ] Gameplay Tags defined
- [ ] Data Assets created
- [ ] Localization complete
- [ ] UI implemented and tested

### Performance
- [ ] Profiled and optimized
- [ ] Memory leaks checked
- [ ] Network bandwidth optimized (for multiplayer)
- [ ] Load times acceptable

### Build
- [ ] Development build successful
- [ ] Shipping build successful
- [ ] All platforms tested
- [ ] Package size acceptable

### Testing
- [ ] Automation tests passing
- [ ] Functional tests passing
- [ ] Play tests completed
- [ ] Edge cases handled

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| **"Unresolved external symbol"** | Check .Build.cs dependencies, ensure module is loaded |
| **Replication not working** | Implement GetLifetimeReplicatedProps, check AActor::bReplicates |
| **Blueprint functions not visible** | Check UFUNCTION specifiers (BlueprintCallable, etc.) |
| **Crash on PIE** | Check for null pointers, uninitialized subsystems |
| **Performance issues** | Use stat commands (stat fps, stat unit, stat game) |
| **Module won't load** | Check plugin descriptor, .Build.cs dependencies |

---

## 📞 Getting Help

### Documentation
- **Main:** README_START_HERE.md
- **Integration:** INTEGRATION_GUIDE.md
- **Per-Module:** Each module's README.md

### Validation
```bash
# Validate all modules
python unreal_suite_validation.py

# Generate all modules
python generate_all_modules.py
```

### Official Resources
- Unreal Engine Documentation: docs.unrealengine.com
- Gameplay Ability System: docs.unrealengine.com/GAS
- Online Subsystem: docs.unrealengine.com/OSS
- Unreal Forums: forums.unrealengine.com

---

## 🎓 Learning Path

### Beginner
1. Start with Core Infrastructure (Module #200)
2. Add Gameplay Framework (Module #202)
3. Build simple systems (Inventory, Save)

### Intermediate
1. Gameplay Ability System (Module #206)
2. Combat System (Module #208)
3. Quest System (Module #209)

### Advanced
1. Multiplayer Core (Module #227)
2. Dedicated Server (Module #229)
3. Custom Rendering (Module #216)

---

**Unreal Agent System v1.0.0**  
**44 Modules | 500+ Systems | Production Ready**
