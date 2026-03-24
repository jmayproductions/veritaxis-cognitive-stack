#pragma once
#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"

class FChaosSolverModule : public IModuleInterface
{
public:
    virtual void StartupModule() override;
    virtual void ShutdownModule() override;
};
