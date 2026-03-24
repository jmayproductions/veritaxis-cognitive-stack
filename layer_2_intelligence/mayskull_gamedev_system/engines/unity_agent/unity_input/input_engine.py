"""
Unity Input System Intelligence - Main Engine
Module #172

Central engine for generating all Unity Input System code.
"""

from .generators.input_manager import InputManagerGenerator
from .generators.controller_touch import ControllerTouchGenerator
from .generators.input_buffer_combo import InputBufferComboGenerator
from .generators.input_recording import InputRecordingGenerator


class InputEngine:
    """Main engine for Unity Input System code generation"""
    
    def __init__(self):
        self.input_manager_generator = InputManagerGenerator()
        self.controller_touch_generator = ControllerTouchGenerator()
        self.input_buffer_combo_generator = InputBufferComboGenerator()
        self.input_recording_generator = InputRecordingGenerator()
    
    def generate_all_input_systems(self) -> dict:
        """
        Generate all input systems
        
        Returns:
            Dictionary of filename -> C# code for all 12 input systems
        """
        
        all_systems = {}
        
        # 1. Input manager systems (2 systems)
        input_manager_systems = self.input_manager_generator.generate_all_input_manager_systems()
        all_systems.update(input_manager_systems)
        
        # 2. Controller and touch systems (3 systems)
        controller_touch_systems = self.controller_touch_generator.generate_all_controller_touch_systems()
        all_systems.update(controller_touch_systems)
        
        # 3. Input buffer and combo systems (4 systems)
        input_buffer_combo_systems = self.input_buffer_combo_generator.generate_all_input_buffer_combo_systems()
        all_systems.update(input_buffer_combo_systems)
        
        # 4. Input recording systems (3 systems)
        input_recording_systems = self.input_recording_generator.generate_all_input_recording_systems()
        all_systems.update(input_recording_systems)
        
        return all_systems


if __name__ == "__main__":
    print("Unity Input System Intelligence - Module #172")
    print("=" * 70)
    print("\nInitializing Input Engine...")
    
    engine = InputEngine()
    
    print("\nGenerating all input systems...")
    systems = engine.generate_all_input_systems()
    
    print(f"\n✓ Generated {len(systems)} Input systems:")
    print("\n[Input Manager - 2 systems]")
    print("  1. InputManager.cs - New Input System integration")
    print("  2. InputRebinding.cs - Runtime key rebinding")
    
    print("\n[Controller & Touch - 3 systems]")
    print("  3. GamepadController.cs - Gamepad with rumble")
    print("  4. TouchInputManager.cs - Multi-touch with gestures")
    print("  5. VirtualJoystick.cs - On-screen joystick")
    
    print("\n[Input Buffer & Combos - 4 systems]")
    print("  6. InputBuffer.cs - Frame-perfect input buffering")
    print("  7. ComboSystem.cs - Fighting game combos")
    print("  8. InputSequenceDetector.cs - Pattern matching")
    print("  9. ActionQueue.cs - Queued action system")
    
    print("\n[Input Recording - 3 systems]")
    print(" 10. InputRecorder.cs - Record input sequences")
    print(" 11. InputPlayback.cs - Playback recordings")
    print(" 12. InputMacro.cs - Automated input macros")
    
    print("\n" + "=" * 70)
    print("Input Engine ready to generate Unity C# code!")
    print("=" * 70)
