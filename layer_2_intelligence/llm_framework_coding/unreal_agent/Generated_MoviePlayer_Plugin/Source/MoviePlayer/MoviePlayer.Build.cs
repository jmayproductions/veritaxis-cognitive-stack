using UnrealBuildTool;

public class MoviePlayer : ModuleRules
{
    public MoviePlayer(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "MoviePlayer" });
    }
}
