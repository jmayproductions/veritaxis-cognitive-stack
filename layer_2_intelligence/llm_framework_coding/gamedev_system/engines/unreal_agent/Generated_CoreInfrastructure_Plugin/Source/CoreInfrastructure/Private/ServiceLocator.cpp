// Copyright 2026. All Rights Reserved.

#include "ServiceLocator.h"

void UServiceLocator::Initialize(FSubsystemCollectionBase& Collection)
{
    Super::Initialize(Collection);
    UE_LOG(LogTemp, Log, TEXT("ServiceLocator Initialized"));
}

void UServiceLocator::Deinitialize()
{
    Services.Empty();
    Super::Deinitialize();
}

void UServiceLocator::RegisterService(TSubclassOf<UObject> ServiceClass, UObject* ServiceInstance)
{
    if (!ServiceClass || !ServiceInstance)
    {
        UE_LOG(LogTemp, Warning, TEXT("Cannot register null service"));
        return;
    }
    
    if (Services.Contains(ServiceClass))
    {
        UE_LOG(LogTemp, Warning, TEXT("Service already registered: %s"), *ServiceClass->GetName());
    }
    
    Services.Add(ServiceClass, ServiceInstance);
    UE_LOG(LogTemp, Log, TEXT("Service Registered: %s"), *ServiceClass->GetName());
}

void UServiceLocator::UnregisterService(TSubclassOf<UObject> ServiceClass)
{
    if (Services.Remove(ServiceClass) > 0)
    {
        UE_LOG(LogTemp, Log, TEXT("Service Unregistered: %s"), *ServiceClass->GetName());
    }
}

UObject* UServiceLocator::GetService(TSubclassOf<UObject> ServiceClass) const
{
    if (const UObject* const* Service = Services.Find(ServiceClass))
    {
        return *Service;
    }
    
    return nullptr;
}

bool UServiceLocator::IsServiceRegistered(TSubclassOf<UObject> ServiceClass) const
{
    return Services.Contains(ServiceClass);
}

TArray<UObject*> UServiceLocator::GetAllServices() const
{
    TArray<UObject*> AllServices;
    Services.GenerateValueArray(AllServices);
    return AllServices;
}