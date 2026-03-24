using UnrealBuildTool;

public class StateTreeSystem : ModuleRules
{
    public StateTreeSystem(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "StateTreeModule" });
    }
}
