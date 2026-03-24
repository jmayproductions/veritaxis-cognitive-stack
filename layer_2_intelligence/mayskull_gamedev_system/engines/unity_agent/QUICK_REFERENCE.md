# Unity Complete Suite - Quick Reference

## 🎯 Module Quick Lookup

| Need | Module | Key Systems |
|------|--------|-------------|
| **Events** | core_infrastructure | EventBus, EventQueue |
| **DI/IoC** | core_infrastructure | ServiceContainer, DependencyInjector |
| **Testing** | testing | TestRunner, PlayModeRunner, PerformanceBenchmark |
| **Building** | build_automation | BuildManager, AssetBundleBuilder |
| **Security** | security | InputValidator, SaveEncryption, AntiCheat |
| **Auth** | cloud_services | AuthManager, OAuth2Login |
| **Cloud Save** | cloud_services | CloudSaveSync, PlayerDataManager |
| **Matchmaking** | cloud_services | MatchmakingService, LobbySystem |
| **Friends** | social | FriendsManager, PartySystem |
| **Leaderboards** | social | LeaderboardManager, RankingSystem |
| **Achievements** | social | AchievementManager, ProgressTracker |
| **Dialogue** | dialogue | DialogueManager, ConversationTree |
| **Inventory** | inventory | InventorySystem, CraftingSystem |
| **Combat** | combat | DamageSystem, TargetingSystem |
| **Quests** | quest | QuestManager, ObjectiveTracker |
| **AI** | ai | BehaviorTree, StateMachine, Pathfinding |
| **Save** | save | SaveManager, AutoSave |
| **Input** | input | InputManager, InputRebinding |
| **UI** | ui | UIManager, MenuSystem |
| **Lighting** | rendering | LightingSystem, LightProbes |
| **Cameras** | rendering | CameraController, CameraShake |
| **Shaders** | shader | ShaderGraph helpers, Custom shaders |
| **VFX** | vfx | ParticleController, EffectSpawner |
| **Procedural** | procedural | TerrainGenerator, DungeonGenerator |
| **Unity 6** | unity6_features | GPUResidentDrawer, AdaptiveProbes |
| **Cutscenes** | cinematics | TimelineController, CutsceneManager |
| **Localization** | localization | LanguageManager, LocalizedText |
| **Analytics** | analytics | AnalyticsManager, EventTracker |
| **Physics** | physics | PhysicsSimulation, Ragdoll |
| **Patterns** | patterns | Singleton, Observer, Factory |
| **Mobile** | mobile | MobileInput, MobileOptimizer |
| **AR/VR** | ar_vr | XRController, ARPlaneDetector |
| **Audio** | audio | AudioManager, MusicSystem |
| **Multiplayer** | multiplayer_intelligence | NetworkSync, ReplicationSystem |

---

## 🚀 Common Code Snippets

### Event Bus
```csharp
// Publish
EventBus.Publish(new PlayerDiedEvent { playerId = 1 });

// Subscribe
EventBus.Subscribe<PlayerDiedEvent>(OnPlayerDied);
```

### Service Container
```csharp
// Register
ServiceContainer.Register<IMyService>(new MyService());

// Resolve
var service = ServiceContainer.Resolve<IMyService>();
```

### Damage System
```csharp
damageSystem.ApplyDamage(target, 50f, DamageType.Physical);
```

### Inventory
```csharp
inventory.AddItem(item, 1);
inventory.RemoveItem(item, 1);
inventory.EquipItem(item, EquipSlot.MainHand);
```

### Quest System
```csharp
questManager.StartQuest("main_quest_1");
questManager.UpdateObjective("kill_enemies", 1);
questManager.CompleteQuest("main_quest_1");
```

### Save/Load
```csharp
saveManager.SaveGame(0); // Slot 0
saveManager.LoadGame(0);
```

### Analytics
```csharp
AnalyticsManager.TrackEvent("level_complete", new { level = 5 });
```

### Localization
```csharp
LanguageManager.SetLanguage("es");
localizedText.key = "ui.button.play";
```

### Cloud Save
```csharp
await CloudSaveSync.SaveToCloud(data);
var data = await CloudSaveSync.LoadFromCloud();
```

### Matchmaking
```csharp
await MatchmakingService.JoinQueue("ranked");
```

---

## 📁 File Structure

```
UnityCompleteSuite/
├── Core/
│   ├── unity_core_infrastructure/
│   ├── unity_testing/
│   └── unity_build_automation/
├── Security/
│   ├── unity_security/
│   └── unity_cloud_services/
├── Social/
│   └── unity_social/
├── Gameplay/
│   ├── unity_dialogue/
│   ├── unity_inventory/
│   ├── unity_combat/
│   ├── unity_quest/
│   ├── unity_ai/
│   ├── unity_save/
│   ├── unity_input/
│   └── unity_ui/
├── Graphics/
│   ├── unity_rendering/
│   ├── unity_shader/
│   ├── unity_vfx/
│   ├── unity_procedural/
│   ├── unity6_features/
│   └── unity_cinematics/
└── Advanced/
    ├── unity_physics/
    ├── unity_patterns/
    ├── unity_mobile/
    ├── unity_ar_vr/
    ├── unity_analytics/
    ├── unity_localization/
    ├── unity_audio/
    └── unity_multiplayer_intelligence/
```

---

## ⚡ Performance Tips

1. **Use Object Pooling** - unity_patterns has ObjectPool
2. **Cache Components** - Don't use GetComponent() in Update()
3. **Use Events** - Replace Update() checks with EventBus
4. **LOD Systems** - unity_rendering has LODController
5. **Profile Often** - unity_testing has PerformanceBenchmark

---

## 🔒 Security Checklist

- [ ] Validate all user input (InputValidator)
- [ ] Encrypt save files (SaveEncryption)
- [ ] Implement anti-cheat (AntiTamper)
- [ ] Secure network traffic (NetworkSecurity)
- [ ] Hash passwords (HashUtility)

---

## ✅ Pre-Launch Checklist

- [ ] All tests passing (unity_testing)
- [ ] Performance benchmarks met
- [ ] Security audit complete
- [ ] Analytics implemented
- [ ] Localization complete
- [ ] Cloud saves working
- [ ] Multiplayer tested
- [ ] Platform builds successful
- [ ] App store assets ready

---

## 🆘 Troubleshooting

| Issue | Solution |
|-------|----------|
| Events not firing | Check EventBus.Initialize() called |
| Services not found | Check ServiceContainer registration |
| Build fails | Check BuildManager configuration |
| Save not working | Check SaveManager initialization |
| Network issues | Check NetworkManager connection |
| Performance low | Run PerformanceBenchmark, check profiler |

---

## 📞 Quick Support

1. Check module README.md
2. Check GENERATION_SUMMARY.md
3. Review code examples in C# comments
4. Run BUILD_COMPLETE.py to regenerate
5. Check UNITY_SUITE_VALIDATION.json for issues
