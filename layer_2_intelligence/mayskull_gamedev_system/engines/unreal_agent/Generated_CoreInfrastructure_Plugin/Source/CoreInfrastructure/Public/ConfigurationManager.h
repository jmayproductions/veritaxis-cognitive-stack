// Copyright 2026. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "ConfigurationManager.generated.h"

/**
 * Runtime configuration management
 */
UCLASS()
class COREINFRASTRUCTURE_API UConfigurationManager : public UGameInstanceSubsystem
{
    GENERATED_BODY()
    
public:
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    
    UFUNCTION(BlueprintCallable, Category = "Configuration")
    void LoadConfiguration(const FString& ConfigPath);
    
    UFUNCTION(BlueprintCallable, Category = "Configuration")
    void SaveConfiguration(const FString& ConfigPath);
    
    UFUNCTION(BlueprintCallable, Category = "Configuration")
    void SetValue(const FString& Key, const FString& Value);
    
    UFUNCTION(BlueprintPure, Category = "Configuration")
    FString GetValue(const FString& Key, const FString& DefaultValue = "") const;
    
    UFUNCTION(BlueprintPure, Category = "Configuration")
    int32 GetIntValue(const FString& Key, int32 DefaultValue = 0) const;
    
    UFUNCTION(BlueprintPure, Category = "Configuration")
    float GetFloatValue(const FString& Key, float DefaultValue = 0.f) const;
    
    UFUNCTION(BlueprintPure, Category = "Configuration")
    bool GetBoolValue(const FString& Key, bool DefaultValue = false) const;
    
private:
    UPROPERTY()
    TMap<FString, FString> ConfigValues;
};