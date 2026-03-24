using UnrealBuildTool;

public class ChaosSolver : ModuleRules
{
    public ChaosSolver(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "Chaos" });
    }
}
