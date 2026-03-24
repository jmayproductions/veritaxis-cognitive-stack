// Copyright 2026. All Rights Reserved.

#include "ConfigurationManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "HAL/PlatformFileManager.h"

void UConfigurationManager::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    
    // Load default configuration
    FString DefaultConfigPath = FPaths::ProjectConfigDir() / TEXT("DefaultGame.ini");
    if (FPaths::FileExists(DefaultConfigPath))
    {
        LoadConfiguration(DefaultConfigPath);
    }
}

void UConfigurationManager::LoadConfiguration(const FString& ConfigPath)
{
    TArray<FString> Lines;
    if (FFileHelper::LoadFileToStringArray(Lines, *ConfigPath))
    {
        for (const FString& Line : Lines)
        {
            FString Key, Value;
            if (Line.Split(TEXT("="), &Key, &Value))
            {
                ConfigValues.Add(Key.TrimStartAndEnd(), Value.TrimStartAndEnd());
            }
        }
        
        UE_LOG(LogTemp, Log, TEXT("Configuration loaded: %s (%d entries)"), *ConfigPath, ConfigValues.Num());
    }
}

void UConfigurationManager::SaveConfiguration(const FString& ConfigPath)
{
    TArray<FString> Lines;
    for (const auto& Pair : ConfigValues)
    {
        Lines.Add(FString::Printf(TEXT("%s=%s"), *Pair.Key, *Pair.Value));
    }
    
    if (FFileHelper::SaveStringArrayToFile(Lines, *ConfigPath))
    {
        UE_LOG(LogTemp, Log, TEXT("Configuration saved: %s"), *ConfigPath);
    }
}

void UConfigurationManager::SetValue(const FString& Key, const FString& Value)
{
    ConfigValues.Add(Key, Value);
}

FString UConfigurationManager::GetValue(const FString& Key, const FString& DefaultValue) const
{
    if (const FString* Value = ConfigValues.Find(Key))
    {
        return *Value;
    }
    return DefaultValue;
}

int32 UConfigurationManager::GetIntValue(const FString& Key, int32 DefaultValue) const
{
    FString Value = GetValue(Key);
    return Value.IsEmpty() ? DefaultValue : FCString::Atoi(*Value);
}

float UConfigurationManager::GetFloatValue(const FString& Key, float DefaultValue) const
{
    FString Value = GetValue(Key);
    return Value.IsEmpty() ? DefaultValue : FCString::Atof(*Value);
}

bool UConfigurationManager::GetBoolValue(const FString& Key, bool DefaultValue) const
{
    FString Value = GetValue(Key).ToLower();
    if (Value.IsEmpty()) return DefaultValue;
    return Value == TEXT("true") || Value == TEXT("1");
}