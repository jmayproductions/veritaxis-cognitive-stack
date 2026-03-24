# Unity Testing Module

**Module #194 - Comprehensive Testing Infrastructure**  
**Version:** 1.0.0  
**Author:** AI Assistant  
**Date:** January 3, 2026

## Overview

The Unity Testing module provides a complete testing framework for Unity projects, covering all aspects of automated testing from unit tests to performance profiling. This module enables robust test-driven development with production-ready testing infrastructure.

## Table of Contents

- [Installation](#installation)
- [Quick Start](#quick-start)
- [Unit Testing](#unit-testing)
- [Integration Testing](#integration-testing)
- [PlayMode Testing](#playmode-testing)
- [Performance Testing](#performance-testing)
- [Best Practices](#best-practices)
- [API Reference](#api-reference)

## Installation

### Step 1: Install Unity Test Framework

Open Package Manager (Window > Package Manager) and install:
- **Unity Test Framework** (com.unity.test-framework)

### Step 2: Generate Testing Systems

```bash
cd unity_testing
python testing_engine.py
```

This generates all C# files in `Generated_Testing_Systems/`.

### Step 3: Setup Test Assemblies

Create two assembly definition files in your Unity project:

**Assets/Tests/Tests.asmdef** (Edit Mode Tests):
```json
{
    "name": "Tests",
    "references": [
        "UnityEngine.TestRunner",
        "UnityEditor.TestRunner"
    ],
    "includePlatforms": [
        "Editor"
    ],
    "optionalUnityReferences": [
        "TestAssemblies"
    ]
}
```

**Assets/Tests/PlayMode/PlayModeTests.asmdef** (Play Mode Tests):
```json
{
    "name": "PlayModeTests",
    "references": [
        "UnityEngine.TestRunner"
    ],
    "includePlatforms": [],
    "optionalUnityReferences": [
        "TestAssemblies"
    ]
}
```

### Step 4: Copy Generated Files

Copy the generated files to your Unity project:

```
Assets/
└── Tests/
    ├── Editor/
    │   ├── Unit/
    │   │   ├── TestRunner.cs
    │   │   ├── MockFactory.cs
    │   │   └── AssertionHelpers.cs
    │   ├── Integration/
    │   │   ├── SceneTestHarness.cs
    │   │   ├── ComponentTester.cs
    │   │   └── SystemTester.cs
    │   └── Performance/
    │       ├── PerformanceBenchmark.cs
    │       ├── StressTest.cs
    │       └── ProfilerIntegration.cs
    └── PlayMode/
        ├── PlayModeRunner.cs
        ├── GameplayTester.cs
        └── UITester.cs
```

## Quick Start

### Writing Your First Unit Test

```csharp
using NUnit.Framework;
using UnityEngine;
using UnityTesting.Unit;

[TestFixture]
public class PlayerHealthTests : TestRunner
{
    [Test]
    public void Player_TakesDamage_HealthDecreases()
    {
        // Arrange
        var player = CreateTestGameObject("Player");
        var health = AddTestComponent<HealthComponent>(player);
        health.SetHealth(100);
        
        // Act
        health.TakeDamage(25);
        
        // Assert
        AssertApproximately(75, health.CurrentHealth);
    }
    
    [Test]
    public void Player_Dies_WhenHealthReachesZero()
    {
        var player = CreateTestGameObject("Player");
        var health = AddTestComponent<HealthComponent>(player);
        health.SetHealth(10);
        
        health.TakeDamage(15);
        
        Assert.IsTrue(health.IsDead);
    }
}
```

### Writing Integration Tests

```csharp
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;
using UnityTesting.Integration;
using System.Collections;

public class CombatSystemTests
{
    [UnityTest]
    public IEnumerator TwoPlayers_Attack_DamageIsApplied()
    {
        var tester = new SystemTester("CombatTest");
        tester.AddActor("Player1", typeof(PlayerController), typeof(HealthComponent));
        tester.AddActor("Player2", typeof(PlayerController), typeof(HealthComponent));
        tester.Setup();
        
        var player1 = tester.GetComponent<PlayerController>("Player1");
        var player2Health = tester.GetComponent<HealthComponent>("Player2");
        float initialHealth = player2Health.CurrentHealth;
        
        player1.Attack(tester.GetActor("Player2"));
        
        yield return new WaitForSeconds(0.5f);
        
        Assert.Less(player2Health.CurrentHealth, initialHealth);
        
        tester.Teardown();
    }
}
```

### Writing PlayMode Tests

```csharp
using UnityEngine;
using UnityEngine.TestTools;
using UnityTesting.PlayMode;
using System.Collections;
using NUnit.Framework;

public class PlayerMovementTests : PlayModeRunner
{
    [UnityTest]
    public IEnumerator Player_PressesJump_Jumps()
    {
        var player = new GameObject("Player");
        var controller = player.AddComponent<PlayerController>();
        
        yield return SimulateButtonPress("Jump");
        yield return SimulateFrames(5);
        
        Assert.Greater(player.transform.position.y, 0.1f);
        
        Object.Destroy(player);
    }
}
```

### Writing Performance Tests

```csharp
using NUnit.Framework;
using UnityTesting.Performance;

[TestFixture]
public class SpawningPerformanceTests
{
    [Test]
    public void SpawnSystem_Spawns100Enemies_UnderBudget()
    {
        var benchmark = new PerformanceBenchmark("Spawn100Enemies");
        var spawner = new EnemySpawner();
        
        benchmark.Measure(() => spawner.SpawnEnemies(100));
        
        // Assert 16ms budget (60 FPS)
        benchmark.AssertPerformance(maxMs: 16.0f, maxMemoryKB: 2048);
    }
}
```

## Unit Testing

### TestRunner Base Class

All unit tests should inherit from `TestRunner`:

```csharp
[TestFixture]
public class MyTests : TestRunner
{
    // Tests here
}
```

**Features:**
- Automatic setup/teardown
- GameObject lifecycle management
- Async test support
- Custom assertions

### Creating Test Objects

```csharp
[Test]
public void TestExample()
{
    // Create GameObject (auto-cleanup)
    var obj = CreateTestGameObject("TestObject");
    
    // Add component
    var component = AddTestComponent<Rigidbody>(obj);
    
    // Test logic
    Assert.IsNotNull(component);
}
```

### Async Tests

```csharp
[UnityTest]
public IEnumerator TestAsync()
{
    var obj = CreateTestGameObject();
    
    // Wait for condition
    yield return WaitForCondition(() => obj.transform.position.y > 5f);
    
    // Wait frames
    yield return WaitFrames(10);
}
```

### MockFactory

Create mock objects for testing:

```csharp
var mockPlayer = MockFactory.CreateMock<IPlayer>()
    .SetupProperty("Health", 100)
    .SetupMethod("Attack", () => Debug.Log("Attacking!"))
    .Build();

MockFactory.RegisterMock(mockPlayer);
```

### Assertion Helpers

Unity-specific assertions:

```csharp
// GameObject assertions
AssertionHelpers.AssertComponentExists<Rigidbody>(gameObject);
AssertionHelpers.AssertActive(gameObject);
AssertionHelpers.AssertLayerEquals(gameObject, 8);

// Transform assertions
AssertionHelpers.AssertPositionEquals(transform, new Vector3(0, 5, 0));
AssertionHelpers.AssertRotationEquals(transform, Quaternion.identity);

// Collection assertions
AssertionHelpers.AssertContains(list, item => item.name == "Player");
```

## Integration Testing

### Scene Testing

Load and test entire scenes:

```csharp
[UnityTest]
public IEnumerator TestGameplayScene()
{
    yield return SceneTestHarness.LoadSceneAsync("GameplayScene");
    
    SceneTestHarness.AssertSceneContains("Player");
    SceneTestHarness.AssertSceneContainsComponent<GameManager>();
    
    var player = SceneTestHarness.FindInScene("Player");
    Assert.IsNotNull(player);
    
    yield return SceneTestHarness.UnloadSceneAsync("GameplayScene");
}
```

### Component Testing

Test components in isolation:

```csharp
[UnityTest]
public IEnumerator TestPlayerController()
{
    var tester = new ComponentTester<PlayerController>();
    tester.Setup();
    
    // Add dependencies
    tester.AddDependency<Rigidbody>();
    tester.AddDependency<CapsuleCollider>();
    
    // Test component
    tester.Component.Move(Vector3.forward);
    
    yield return tester.WaitForState(c => c.IsMoving, 2f);
    
    tester.AssertValidState(c => c.Velocity.magnitude > 0);
    
    tester.Teardown();
}
```

### System Testing

Test multi-component systems:

```csharp
[UnityTest]
public IEnumerator TestInventorySystem()
{
    var tester = new SystemTester("InventorySystem");
    tester.AddActor("Player", typeof(InventoryComponent));
    tester.AddActor("Item", typeof(PickupItem));
    tester.Setup();
    
    var inventory = tester.GetComponent<InventoryComponent>("Player");
    var item = tester.GetComponent<PickupItem>("Item");
    
    inventory.AddItem(item);
    
    yield return tester.WaitForSystemState(
        t => t.GetComponent<InventoryComponent>("Player").ItemCount > 0);
    
    Assert.AreEqual(1, inventory.ItemCount);
    
    tester.Teardown();
}
```

## PlayMode Testing

### PlayMode Runner

Base class for play mode tests:

```csharp
public class GameplayTests : PlayModeRunner
{
    [UnityTest]
    public IEnumerator TestGameplay()
    {
        // Simulate frames
        yield return SimulateFrames(60);
        
        // Simulate time
        yield return SimulateSeconds(2.0f);
        
        // Control time
        SetTimeScale(2.0f); // Fast-forward
        
        // Wait for condition
        yield return WaitForCondition(() => player.IsReady);
    }
}
```

### Gameplay Testing

Test gameplay mechanics:

```csharp
[UnityTest]
public IEnumerator TestPlayerCollision()
{
    var player = CreatePlayer();
    var enemy = CreateEnemy();
    
    yield return GameplayTester.TestCollision(
        player, enemy,
        (p, e) => Debug.Log("Collision detected!"));
}

[UnityTest]
public IEnumerator TestPickup()
{
    yield return GameplayTester.TestPickup(
        player, pickup,
        () => player.GetComponent<Inventory>().HasItem("Coin"));
}
```

### UI Testing

Test Unity UI interactions:

```csharp
[UnityTest]
public IEnumerator TestButton()
{
    UITester.EnsureEventSystem();
    
    var button = FindButton("StartButton");
    yield return UITester.ClickButton(button);
    
    UITester.AssertButtonInteractable(button, true);
}

[UnityTest]
public IEnumerator TestInputField()
{
    var inputField = FindInputField("Username");
    yield return UITester.EnterText(inputField, "TestUser");
    
    UITester.AssertTextEquals(inputField.textComponent, "TestUser");
}
```

## Performance Testing

### Benchmarking

Measure execution time and memory:

```csharp
[Test]
public void BenchmarkPathfinding()
{
    var benchmark = new PerformanceBenchmark("Pathfinding");
    
    var metrics = benchmark.Measure(() => 
    {
        pathfinder.FindPath(start, end);
    }, iterations: 100);
    
    benchmark.AssertPerformance(
        maxMs: 5.0f,
        maxMemoryKB: 512);
    
    Debug.Log($"Avg: {metrics.ExecutionTimeMs:F3}ms");
}
```

### Stress Testing

Test system stability under load:

```csharp
[UnityTest]
public IEnumerator StressTestSpawning()
{
    var stressTest = new StressTest("SpawnStress");
    
    yield return stressTest.StressTestOperation(
        () => spawner.SpawnEnemy(),
        operationCount: 1000,
        duration: 10f,
        targetFrameRate: 30f);
    
    stressTest.AssertStable(minAllowedFPS: 25f);
    stressTest.AssertCompletionRate(minCompletionPercent: 95f);
}
```

### Profiler Integration

Use Unity Profiler in tests:

```csharp
[Test]
public void ProfileOperation()
{
    ProfilerIntegration.BeginSample("ExpensiveOperation");
    
    ExpensiveOperation();
    
    ProfilerIntegration.EndSample();
    
    var stats = ProfilerIntegration.GetStats("ExpensiveOperation");
    Assert.Less(stats.AverageMemoryKB, 100f);
}
```

## Best Practices

### Test Organization

```
Tests/
├── Editor/
│   ├── Unit/
│   │   ├── Player/
│   │   ├── Inventory/
│   │   └── Combat/
│   └── Integration/
│       ├── Systems/
│       └── Scenes/
└── PlayMode/
    ├── Gameplay/
    ├── UI/
    └── Performance/
```

### Naming Conventions

```csharp
// Pattern: MethodName_StateUnderTest_ExpectedBehavior
[Test]
public void Player_TakesDamage_HealthDecreases() { }

[Test]
public void Inventory_AddItem_WhenFull_ThrowsException() { }

[UnityTest]
public IEnumerator Enemy_SeesPlayer_StartsChasing() { }
```

### Test Independence

```csharp
// ✅ Good - Each test is independent
[Test]
public void Test1()
{
    var obj = CreateTestGameObject();
    // Test logic
}

[Test]
public void Test2()
{
    var obj = CreateTestGameObject();
    // Different test logic
}

// ❌ Bad - Tests share state
private GameObject sharedObject;

[Test]
public void Test1()
{
    sharedObject.transform.position = Vector3.zero;
}

[Test]
public void Test2()
{
    // Depends on Test1
    Assert.AreEqual(Vector3.zero, sharedObject.transform.position);
}
```

### Performance Budgets

```csharp
// Set realistic performance targets
[Test]
public void TestPerformance()
{
    var benchmark = new PerformanceBenchmark("Operation");
    benchmark.Measure(() => Operation());
    
    // 60 FPS = 16.67ms per frame
    benchmark.AssertPerformance(maxMs: 1.0f); // 1ms for this operation
}
```

## API Reference

### TestRunner

| Method | Description |
|--------|-------------|
| `Setup()` | Called before each test |
| `Teardown()` | Called after each test |
| `CreateTestGameObject(name)` | Create GameObject with auto-cleanup |
| `AddTestComponent<T>(obj)` | Add component to GameObject |
| `WaitForCondition(predicate)` | Wait until condition is true |
| `WaitFrames(count)` | Wait for specified frames |
| `AssertApproximately(expected, actual)` | Assert float equality |

### SceneTestHarness

| Method | Description |
|--------|-------------|
| `LoadSceneAsync(sceneName)` | Load scene for testing |
| `UnloadSceneAsync(sceneName)` | Unload test scene |
| `FindInScene(objectName)` | Find GameObject in scene |
| `WaitForGameObject(name)` | Wait for object to appear |
| `AssertSceneContains(objectName)` | Assert scene contains object |

### PerformanceBenchmark

| Method | Description |
|--------|-------------|
| `Measure(operation, iterations)` | Measure sync operation |
| `MeasureAsync(operation)` | Measure async operation |
| `AssertPerformance(maxMs, maxMemoryKB)` | Assert performance requirements |
| `GetAverage()` | Get average metrics |

## Troubleshooting

### Tests Not Appearing

- Ensure Unity Test Framework is installed
- Check assembly definitions reference test assemblies
- Refresh Test Runner window

### Scene Loading Fails

- Add scenes to Build Settings
- Use correct scene names (case-sensitive)
- Check scene paths

### Performance Tests Inconsistent

- Run multiple iterations
- Disable other applications
- Use Release builds for accurate results
- Account for JIT warmup

## Support

For issues or questions:
- Check Unity Test Framework documentation
- Review NUnit documentation
- Examine generated example tests

---

**Module #194 - Unity Testing Framework**  
*Production-Ready Testing Infrastructure*
