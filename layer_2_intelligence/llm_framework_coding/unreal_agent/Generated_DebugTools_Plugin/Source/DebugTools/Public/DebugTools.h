#pragma once
#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"

class FDebugToolsModule : public IModuleInterface
{
public:
    virtual void StartupModule() override;
    virtual void ShutdownModule() override;
};
