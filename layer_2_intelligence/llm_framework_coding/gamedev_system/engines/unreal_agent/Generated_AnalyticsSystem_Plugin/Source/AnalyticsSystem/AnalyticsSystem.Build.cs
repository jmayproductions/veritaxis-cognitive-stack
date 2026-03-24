using UnrealBuildTool;

public class AnalyticsSystem : ModuleRules
{
    public AnalyticsSystem(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "AnalyticsET" });
    }
}
