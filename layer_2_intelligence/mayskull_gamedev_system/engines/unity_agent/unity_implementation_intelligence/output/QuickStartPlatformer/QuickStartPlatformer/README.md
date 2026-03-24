# QuickStartPlatformer

A Unity 2D game project.

## Setup

1. Open the project in Unity 6 or later
2. Wait for package resolution to complete
3. Open `Assets/Scenes/MainMenu.unity` to start

## Project Structure

- `Assets/Scripts/` - C# game scripts organized by feature
- `Assets/Prefabs/` - Reusable game objects
- `Assets/Scenes/` - Game scenes
- `Assets/Art/` - Visual assets (sprites, textures, materials)
- `Assets/Data/` - ScriptableObjects for game data
- `Assets/Resources/` - Runtime-loadable assets

## Assembly Definitions

This project uses assembly definitions for faster compilation:
- `QuickStartPlatformer.Runtime` - Main game code
- `QuickStartPlatformer.Editor` - Editor-only scripts
- `QuickStartPlatformer.Tests` - Unit and integration tests

## Input System

This project uses Unity's new Input System. Player input is configured in `Assets/Settings/InputActions.inputactions`.

## Getting Started

See the sample scene in `Assets/Samples/Scenes/` for examples of:
- Player movement
- Enemy AI
- Combat system
- UI integration

## Building

Build settings are configured for 2D projects. Use `File > Build Settings` to configure your target platform.
