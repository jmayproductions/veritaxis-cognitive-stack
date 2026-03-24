using UnrealBuildTool;

public class GeometryScript : ModuleRules
{
    public GeometryScript(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "GeometryScriptingCore" });
    }
}
