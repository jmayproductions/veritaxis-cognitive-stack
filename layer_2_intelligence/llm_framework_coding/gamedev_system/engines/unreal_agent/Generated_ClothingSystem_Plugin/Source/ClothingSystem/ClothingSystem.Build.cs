using UnrealBuildTool;

public class ClothingSystem : ModuleRules
{
    public ClothingSystem(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "ClothingSystemRuntimeCommon" });
    }
}
