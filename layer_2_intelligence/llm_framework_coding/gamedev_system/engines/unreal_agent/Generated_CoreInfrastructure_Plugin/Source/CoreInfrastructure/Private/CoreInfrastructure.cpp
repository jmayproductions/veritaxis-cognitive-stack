// Copyright 2026. All Rights Reserved.

#include "CoreInfrastructure.h"

#define LOCTEXT_NAMESPACE "FCoreInfrastructureModule"

void FCoreInfrastructureModule::StartupModule()
{
    UE_LOG(LogTemp, Log, TEXT("CoreInfrastructure Module Started"));
}

void FCoreInfrastructureModule::ShutdownModule()
{
    UE_LOG(LogTemp, Log, TEXT("CoreInfrastructure Module Shutdown"));
}

#undef LOCTEXT_NAMESPACE

IMPLEMENT_MODULE(FCoreInfrastructureModule, CoreInfrastructure)