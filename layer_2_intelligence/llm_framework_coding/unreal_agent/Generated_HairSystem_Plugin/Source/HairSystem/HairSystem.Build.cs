using UnrealBuildTool;

public class HairSystem : ModuleRules
{
    public HairSystem(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "HairStrandsCore" });
    }
}
