// Copyright 2026. All Rights Reserved.

#include "EventBusSubsystem.h"
#include "Engine/GameInstance.h"

void UEventBusSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    UE_LOG(LogTemp, Log, TEXT("EventBusSubsystem Initialized"));
}

void UEventBusSubsystem::Deinitialize()
{
    ClearAllSubscriptions();
    Super::Deinitialize();
}

void UEventBusSubsystem::PublishEvent(FGameplayTag EventTag, UObject* Payload, const FString& Data)
{
    if (!EventTag.IsValid())
    {
        UE_LOG(LogTemp, Warning, TEXT("Attempted to publish event with invalid tag"));
        return;
    }
    
    // Create event
    FGameEvent GameEvent;
    GameEvent.EventTag = EventTag;
    GameEvent.Payload = Payload;
    GameEvent.EventData = Data;
    GameEvent.Timestamp = GetWorld()->GetTimeSeconds();
    
    // Store in history
    if (!EventHistory.Contains(EventTag))
    {
        EventHistory.Add(EventTag, TArray<FGameEvent>());
    }
    
    TArray<FGameEvent>& History = EventHistory[EventTag];
    History.Add(GameEvent);
    
    // Trim history if needed
    if (History.Num() > MaxHistorySize)
    {
        History.RemoveAt(0, History.Num() - MaxHistorySize);
    }
    
    // Broadcast to subscribers
    if (EventSubscriptions.Contains(EventTag))
    {
        EventSubscriptions[EventTag].Broadcast(GameEvent);
    }
    
    UE_LOG(LogTemp, Verbose, TEXT("Event Published: %s"), *EventTag.ToString());
}

void UEventBusSubsystem::SubscribeToEvent(FGameplayTag EventTag, const FOnGameEvent& Callback)
{
    if (!EventTag.IsValid())
    {
        return;
    }
    
    if (!EventSubscriptions.Contains(EventTag))
    {
        EventSubscriptions.Add(EventTag, FOnGameEvent());
    }
    
    // Note: Dynamic delegates don't support += operator in C++
    // This is typically bound from Blueprint
}

void UEventBusSubsystem::UnsubscribeFromEvent(FGameplayTag EventTag)
{
    if (EventSubscriptions.Contains(EventTag))
    {
        EventSubscriptions[EventTag].Clear();
    }
}

void UEventBusSubsystem::ClearAllSubscriptions()
{
    for (auto& Pair : EventSubscriptions)
    {
        Pair.Value.Clear();
    }
    EventSubscriptions.Empty();
}

TArray<FGameEvent> UEventBusSubsystem::GetEventHistory(FGameplayTag EventTag, int32 MaxEvents) const
{
    if (EventHistory.Contains(EventTag))
    {
        const TArray<FGameEvent>& History = EventHistory[EventTag];
        int32 StartIndex = FMath::Max(0, History.Num() - MaxEvents);
        return TArray<FGameEvent>(History.GetData() + StartIndex, History.Num() - StartIndex);
    }
    
    return TArray<FGameEvent>();
}