// Copyright 2026. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "GameplayTagContainer.h"
#include "EventBusSubsystem.generated.h"

/**
 * Event data structure
 */
USTRUCT(BlueprintType)
struct FGameEvent
{
    GENERATED_BODY()
    
    UPROPERTY(BlueprintReadWrite)
    FGameplayTag EventTag;
    
    UPROPERTY(BlueprintReadWrite)
    UObject* Payload = nullptr;
    
    UPROPERTY(BlueprintReadWrite)
    FString EventData;
    
    UPROPERTY(BlueprintReadWrite)
    float Timestamp = 0.f;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FOnGameEvent, const FGameEvent&, GameEvent);

/**
 * Global event bus for decoupled communication
 */
UCLASS()
class COREINFRASTRUCTURE_API UEventBusSubsystem : public UGameInstanceSubsystem
{
    GENERATED_BODY()
    
public:
    // Subsystem interface
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    virtual void Deinitialize() override;
    
    /**
     * Publish event to all subscribers
     */
    UFUNCTION(BlueprintCallable, Category = "Event Bus")
    void PublishEvent(FGameplayTag EventTag, UObject* Payload = nullptr, const FString& Data = "");
    
    /**
     * Subscribe to event with dynamic delegate
     */
    UFUNCTION(BlueprintCallable, Category = "Event Bus")
    void SubscribeToEvent(FGameplayTag EventTag, const FOnGameEvent& Callback);
    
    /**
     * Unsubscribe from event
     */
    UFUNCTION(BlueprintCallable, Category = "Event Bus")
    void UnsubscribeFromEvent(FGameplayTag EventTag);
    
    /**
     * Clear all subscriptions
     */
    UFUNCTION(BlueprintCallable, Category = "Event Bus")
    void ClearAllSubscriptions();
    
    /**
     * Get event history
     */
    UFUNCTION(BlueprintPure, Category = "Event Bus")
    TArray<FGameEvent> GetEventHistory(FGameplayTag EventTag, int32 MaxEvents = 10) const;
    
private:
    // Event subscriptions by tag
    TMap<FGameplayTag, FOnGameEvent> EventSubscriptions;
    
    // Event history for debugging
    TMap<FGameplayTag, TArray<FGameEvent>> EventHistory;
    
    // Maximum history size per event
    int32 MaxHistorySize = 100;
};