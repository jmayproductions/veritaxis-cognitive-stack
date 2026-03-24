using UnrealBuildTool;

public class MetasoundSystem : ModuleRules
{
    public MetasoundSystem(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "MetasoundEngine" });
    }
}
