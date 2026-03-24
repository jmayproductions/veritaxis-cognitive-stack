"""
Unity Implementation Intelligence Engine

Main orchestrator that transforms game design concepts into Unity C# projects.
Integrates with game_design_intelligence module.
"""

import sys
from pathlib import Path
from typing import Dict, List, Any, Optional

# Add parent directory to path for imports
module_root = Path(__file__).parent.parent.parent
if str(module_root) not in sys.path:
    sys.path.insert(0, str(module_root))

from unity_implementation_intelligence.generators.csharp_generator import CSharpGenerator, UnityScript
from unity_implementation_intelligence.generators.project_scaffolder import ProjectScaffolder
from unity_implementation_intelligence.mappers.component_mapper import ComponentMapper, ComponentMapping


class UnityImplementationEngine:
    """
    Transforms game design schemas into complete Unity projects.
    
    Bridges conceptual game design (from game_design_intelligence) with
    production-ready Unity implementation.
    """
    
    def __init__(self):
        self.csharp_gen = CSharpGenerator()
        self.scaffolder = ProjectScaffolder()
        self.mapper = ComponentMapper()
        
        # Try to import game_design_intelligence
        self.game_design_available = False
        try:
            from game_design_intelligence import GameDesignEngine
            from game_design_intelligence.core.game_schema import GameDesignSchema
            self.game_design_available = True
        except ImportError:
            pass
    
    def generate_unity_project(
        self,
        game_concept: str,
        output_path: Path,
        project_name: str = "GameProject",
        game_type: str = "2D",
        mechanics: Optional[List[str]] = None,
        include_physics: bool = True
    ) -> Dict[str, Any]:
        """
        Generate complete Unity project from game concept.
        
        Args:
            game_concept: High-level game description
            output_path: Where to create the project
            project_name: Name of Unity project
            game_type: "2D" or "3D"
            mechanics: List of mechanics to implement
            include_physics: Whether to integrate physics_math_intelligence
            
        Returns:
            Dictionary with project info and generated files
        """
        
        if mechanics is None:
            mechanics = self._infer_mechanics(game_concept)
        
        # Step 1: Create project structure
        project_info = self.scaffolder.create_project_structure(
            output_path=output_path,
            project_name=project_name,
            game_type=game_type,
            include_samples=True
        )
        
        project_root = Path(project_info["project_path"])
        scripts_path = project_root / "Assets" / "Scripts"
        
        # Step 2: Map mechanics to components
        player_mappings = self.mapper.map_player_mechanics(mechanics)
        ui_mappings = self.mapper.map_ui_system("hud")
        
        # Step 3: Generate scripts
        generated_scripts = []
        
        # Player controller
        player_script = self.csharp_gen.generate_player_controller(
            mechanics=mechanics,
            input_type="new"
        )
        self._write_script(player_script, scripts_path / "Player")
        generated_scripts.append(player_script.filename)
        
        # Health system (if combat)
        if any(m in str(mechanics).lower() for m in ["combat", "attack", "damage"]):
            health_script = self.csharp_gen.generate_health_system()
            self._write_script(health_script, scripts_path / "Combat")
            generated_scripts.append(health_script.filename)
            
            # Enemy AI
            enemy_script = self.csharp_gen.generate_enemy_ai()
            self._write_script(enemy_script, scripts_path / "Enemies")
            generated_scripts.append(enemy_script.filename)
            
            # Weapon data ScriptableObject
            weapon_data = self.csharp_gen.generate_scriptable_object(
                class_name="WeaponData",
                properties={
                    "weaponName": "string",
                    "damage": "int",
                    "attackSpeed": "float",
                    "range": "float",
                    "weaponSprite": "Sprite"
                },
                menu_name="Game/Weapons/New Weapon"
            )
            self._write_script(weapon_data, scripts_path / "Data")
            generated_scripts.append(weapon_data.filename)
        
        # Game manager singleton
        game_manager = self._generate_game_manager(project_name)
        self._write_script(game_manager, scripts_path / "Managers")
        generated_scripts.append(game_manager.filename)
        
        # Step 4: Generate Input Actions
        input_actions_path = self.scaffolder.create_input_actions(
            project_root=project_root,
            mechanics=mechanics
        )
        
        # Step 5: Architecture recommendations
        architecture = self.mapper.recommend_architecture(
            game_genre=self._infer_genre(game_concept),
            scope="medium"
        )
        
        # Step 6: Complexity estimate
        all_mappings = player_mappings + ui_mappings
        complexity = self.mapper.estimate_complexity(all_mappings)
        
        # Step 7: Physics integration (if available and requested)
        physics_integrated = False
        if include_physics:
            try:
                from physics_math_intelligence import PhysicsMathEngine
                physics_script = self._generate_physics_integration(project_name)
                self._write_script(physics_script, scripts_path / "Utilities")
                generated_scripts.append(physics_script.filename)
                physics_integrated = True
            except ImportError:
                pass
        
        return {
            "project_path": str(project_root),
            "project_name": project_name,
            "game_type": game_type,
            "unity_version": project_info["unity_version"],
            "folders_created": len(project_info["folders_created"]),
            "scripts_generated": len(generated_scripts),
            "script_files": generated_scripts,
            "input_actions_path": input_actions_path,
            "mechanics_implemented": mechanics,
            "component_mappings": len(all_mappings),
            "architecture_recommendations": architecture,
            "complexity_estimate": complexity,
            "physics_integrated": physics_integrated,
            "packages_installed": project_info["packages"]
        }
    
    def generate_from_game_design_schema(
        self,
        schema_dict: Dict[str, Any],
        output_path: Path,
        project_name: str = "GameProject"
    ) -> Dict[str, Any]:
        """
        Generate Unity project from game_design_intelligence schema.
        
        Args:
            schema_dict: GameDesignSchema as dictionary
            output_path: Where to create the project
            project_name: Name of Unity project
            
        Returns:
            Dictionary with project info
        """
        
        # Extract info from schema
        game_type = "2D" if "2D" in schema_dict.get("technical_constraints", {}).get("rendering", "") else "3D"
        
        mechanics = schema_dict.get("mechanics", [])
        genre = schema_dict.get("genre", "action")
        
        # Use the main generation method
        result = self.generate_unity_project(
            game_concept=schema_dict.get("concept", ""),
            output_path=output_path,
            project_name=project_name,
            game_type=game_type,
            mechanics=mechanics,
            include_physics=True
        )
        
        # Add schema-specific info
        result["source_schema"] = {
            "genre": genre,
            "mechanics_count": len(mechanics),
            "has_procedural": "procedural" in str(schema_dict).lower(),
            "has_narrative": bool(schema_dict.get("narrative_structure"))
        }
        
        return result
    
    def _write_script(self, script: UnityScript, target_path: Path):
        """Write Unity script to file"""
        target_path.mkdir(parents=True, exist_ok=True)
        script_file = target_path / script.filename
        script_file.write_text(script.get_full_code())
    
    def _infer_mechanics(self, concept: str) -> List[str]:
        """Infer mechanics from game concept description"""
        concept_lower = concept.lower()
        
        mechanics = []
        
        if any(word in concept_lower for word in ["move", "walk", "run", "platformer"]):
            mechanics.append("movement")
        
        if any(word in concept_lower for word in ["jump", "platform"]):
            mechanics.append("jump")
        
        if any(word in concept_lower for word in ["attack", "combat", "fight", "weapon"]):
            mechanics.append("combat")
        
        if any(word in concept_lower for word in ["dash", "dodge", "roll"]):
            mechanics.append("dash")
        
        if any(word in concept_lower for word in ["inventory", "collect", "item"]):
            mechanics.append("inventory")
        
        return mechanics if mechanics else ["movement", "jump"]
    
    def _infer_genre(self, concept: str) -> str:
        """Infer game genre from concept"""
        concept_lower = concept.lower()
        
        if "platformer" in concept_lower or "jump" in concept_lower:
            return "platformer"
        elif "rpg" in concept_lower or "role-playing" in concept_lower:
            return "rpg"
        elif "roguelike" in concept_lower or "roguelite" in concept_lower:
            return "roguelike"
        elif "shooter" in concept_lower:
            return "shooter"
        elif "puzzle" in concept_lower:
            return "puzzle"
        else:
            return "action"
    
    def _generate_game_manager(self, project_name: str) -> UnityScript:
        """Generate singleton game manager"""
        
        code = f"""using UnityEngine;
using UnityEngine.SceneManagement;

namespace {project_name}.Managers
{{
    public class GameManager : MonoBehaviour
    {{
        private static GameManager instance;
        
        public static GameManager Instance
        {{
            get
            {{
                if (instance == null)
                {{
                    instance = FindObjectOfType<GameManager>();
                    
                    if (instance == null)
                    {{
                        GameObject go = new GameObject("GameManager");
                        instance = go.AddComponent<GameManager>();
                    }}
                }}
                return instance;
            }}
        }}
        
        [Header("Game State")]
        [SerializeField] private bool isPaused;
        
        private void Awake()
        {{
            if (instance == null)
            {{
                instance = this;
                DontDestroyOnLoad(gameObject);
                Initialize();
            }}
            else if (instance != this)
            {{
                Destroy(gameObject);
            }}
        }}
        
        private void Initialize()
        {{
            // Initialize game systems
            Debug.Log("GameManager initialized");
        }}
        
        public void PauseGame()
        {{
            isPaused = true;
            Time.timeScale = 0f;
        }}
        
        public void ResumeGame()
        {{
            isPaused = false;
            Time.timeScale = 1f;
        }}
        
        public void LoadScene(string sceneName)
        {{
            SceneManager.LoadScene(sceneName);
        }}
        
        public void RestartScene()
        {{
            SceneManager.LoadScene(SceneManager.GetActiveScene().name);
        }}
        
        public void QuitGame()
        {{
            #if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
            #else
            Application.Quit();
            #endif
        }}
    }}
}}"""
        
        return UnityScript(
            filename="GameManager.cs",
            namespace=f"{project_name}.Managers",
            class_name="GameManager",
            base_class="MonoBehaviour",
            code=code,
            dependencies=["UnityEngine", "UnityEngine.SceneManagement"]
        )
    
    def _generate_physics_integration(self, project_name: str) -> UnityScript:
        """Generate physics integration wrapper for physics_math_intelligence"""
        
        code = f"""using UnityEngine;
using System.Collections.Generic;

namespace {project_name}.Utilities
{{
    /// <summary>
    /// Integrates physics_math_intelligence module with Unity.
    /// Provides Unity-specific wrappers for physics calculations.
    /// </summary>
    public static class PhysicsIntegration
    {{
        /// <summary>
        /// Calculate jump parameters for Unity physics
        /// </summary>
        public static (float initialVelocity, float gravity) CalculateJump(float jumpHeight, float timeToApex)
        {{
            // v0 = sqrt(2 * g * h)
            // g = 2 * h / t^2
            float gravity = (2f * jumpHeight) / (timeToApex * timeToApex);
            float initialVelocity = Mathf.Sqrt(2f * gravity * jumpHeight);
            
            return (initialVelocity, gravity);
        }}
        
        /// <summary>
        /// Generate screen shake offsets
        /// </summary>
        public static List<Vector2> GenerateScreenShake(float amplitude, float frequency, float duration, float decay)
        {{
            List<Vector2> offsets = new List<Vector2>();
            float samples = duration * 60f; // 60 FPS
            
            for (int i = 0; i < samples; i++)
            {{
                float t = i / 60f;
                float damping = Mathf.Exp(-decay * t);
                float angle = frequency * t * Mathf.PI * 2f;
                
                Vector2 offset = new Vector2(
                    Mathf.Cos(angle) * amplitude * damping,
                    Mathf.Sin(angle) * amplitude * damping
                );
                
                offsets.Add(offset);
            }}
            
            return offsets;
        }}
        
        /// <summary>
        /// Calculate dash with easing
        /// </summary>
        public static List<float> CalculateDash(float distance, float duration)
        {{
            List<float> positions = new List<float>();
            float samples = duration * 60f;
            
            for (int i = 0; i <= samples; i++)
            {{
                float t = i / samples;
                // Ease out quad
                float eased = 1f - (1f - t) * (1f - t);
                positions.Add(eased * distance);
            }}
            
            return positions;
        }}
        
        /// <summary>
        /// Simple parabolic trajectory
        /// </summary>
        public static Vector2 CalculateProjectilePosition(Vector2 start, Vector2 velocity, float gravity, float time)
        {{
            return new Vector2(
                start.x + velocity.x * time,
                start.y + velocity.y * time - 0.5f * gravity * time * time
            );
        }}
    }}
}}"""
        
        return UnityScript(
            filename="PhysicsIntegration.cs",
            namespace=f"{project_name}.Utilities",
            class_name="PhysicsIntegration",
            base_class="static class",
            code=code,
            dependencies=["UnityEngine", "System.Collections.Generic"]
        )
