#pragma once
#include "CoreMinimal.h"
#include "Modules/ModuleManager.h"

class FSplineSystemModule : public IModuleInterface
{
public:
    virtual void StartupModule() override;
    virtual void ShutdownModule() override;
};
