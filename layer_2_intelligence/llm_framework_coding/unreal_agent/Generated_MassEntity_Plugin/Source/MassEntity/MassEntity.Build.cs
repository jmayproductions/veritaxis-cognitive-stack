using UnrealBuildTool;

public class MassEntity : ModuleRules
{
    public MassEntity(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "MassEntity" });
    }
}
