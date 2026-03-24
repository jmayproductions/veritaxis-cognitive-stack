// Copyright 2026. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "ServiceLocator.generated.h"

/**
 * Service locator for dependency injection
 * Allows registering and resolving services globally
 */
UCLASS()
class COREINFRASTRUCTURE_API UServiceLocator : public UGameInstanceSubsystem
{
    GENERATED_BODY()
    
public:
    // Subsystem interface
    virtual void Initialize(FSubsystemCollectionBase& Collection) override;
    virtual void Deinitialize() override;
    
    /**
     * Register service instance
     */
    UFUNCTION(BlueprintCallable, Category = "Service Locator")
    void RegisterService(TSubclassOf<UObject> ServiceClass, UObject* ServiceInstance);
    
    /**
     * Unregister service
     */
    UFUNCTION(BlueprintCallable, Category = "Service Locator")
    void UnregisterService(TSubclassOf<UObject> ServiceClass);
    
    /**
     * Get service instance
     */
    UFUNCTION(BlueprintPure, Category = "Service Locator")
    UObject* GetService(TSubclassOf<UObject> ServiceClass) const;
    
    /**
     * Check if service is registered
     */
    UFUNCTION(BlueprintPure, Category = "Service Locator")
    bool IsServiceRegistered(TSubclassOf<UObject> ServiceClass) const;
    
    /**
     * Get all registered services
     */
    UFUNCTION(BlueprintPure, Category = "Service Locator")
    TArray<UObject*> GetAllServices() const;
    
    /**
     * Type-safe template access
     */
    template<typename T>
    T* GetService() const
    {
        return Cast<T>(GetService(T::StaticClass()));
    }
    
private:
    // Registered services
    UPROPERTY()
    TMap<TSubclassOf<UObject>, UObject*> Services;
};