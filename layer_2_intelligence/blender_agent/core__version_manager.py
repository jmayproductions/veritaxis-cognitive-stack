"""
BlenderVersionManager - Version Detection & Compatibility
==========================================================

Automatic detection of Blender installations and API compatibility handling.
"""

import subprocess
import re
import platform
from pathlib import Path
from typing import Optional, List, Dict, Tuple
from dataclasses import dataclass
from enum import Enum


class BlenderVersion(Enum):
    """Blender major versions"""
    V2_8 = "2.8"
    V2_9 = "2.9"
    V3_0 = "3.0"
    V3_1 = "3.1"
    V3_2 = "3.2"
    V3_3 = "3.3"
    V3_4 = "3.4"
    V3_5 = "3.5"
    V3_6 = "3.6"
    V4_0 = "4.0"
    V4_1 = "4.1"
    V4_2 = "4.2"
    UNKNOWN = "unknown"


@dataclass
class BlenderInstallation:
    """Information about a Blender installation"""
    path: Path
    version: str
    version_tuple: Tuple[int, int, int]
    build_date: Optional[str]
    build_hash: Optional[str]
    python_version: Optional[str]
    supports_cycles_x: bool = False
    supports_eevee_next: bool = False
    supports_geometry_nodes_3: bool = False
    
    @property
    def major_minor(self) -> str:
        """Get major.minor version string"""
        return f"{self.version_tuple[0]}.{self.version_tuple[1]}"
    
    @property
    def is_modern(self) -> bool:
        """Check if Blender 3.0+"""
        return self.version_tuple[0] >= 3
    
    @property
    def is_latest(self) -> bool:
        """Check if Blender 4.0+"""
        return self.version_tuple[0] >= 4


class BlenderVersionManager:
    """
    Manages Blender version detection and compatibility.
    
    Features:
    - Auto-detect Blender installations
    - Version compatibility checking
    - API compatibility layer
    - Feature detection
    """
    
    # Common Blender installation paths by platform
    SEARCH_PATHS = {
        'Windows': [
            Path(r"C:\Program Files\Blender Foundation"),
            Path(r"C:\Program Files (x86)\Blender Foundation"),
            Path.home() / "AppData" / "Roaming" / "Blender Foundation",
            Path(r"C:\Blender"),
        ],
        'Darwin': [  # macOS
            Path("/Applications"),
            Path.home() / "Applications",
            Path("/usr/local/bin"),
        ],
        'Linux': [
            Path("/usr/bin"),
            Path("/usr/local/bin"),
            Path("/opt/blender"),
            Path.home() / ".local" / "bin",
            Path("/snap/bin"),
        ]
    }
    
    def __init__(self):
        self.installations: List[BlenderInstallation] = []
        self.default_installation: Optional[BlenderInstallation] = None
    
    def find_installations(self) -> List[BlenderInstallation]:
        """Find all Blender installations on system"""
        system = platform.system()
        search_paths = self.SEARCH_PATHS.get(system, [])
        
        installations = []
        
        # Search in known paths
        for base_path in search_paths:
            if not base_path.exists():
                continue
            
            # Look for blender executables
            if system == 'Windows':
                pattern = '**/blender.exe'
            else:
                pattern = '**/blender'
            
            for blender_path in base_path.glob(pattern):
                if blender_path.is_file():
                    install = self._probe_installation(blender_path)
                    if install:
                        installations.append(install)
        
        # Check PATH environment
        path_install = self._check_path_blender()
        if path_install:
            # Avoid duplicates
            if not any(i.path == path_install.path for i in installations):
                installations.append(path_install)
        
        # Sort by version (newest first)
        installations.sort(key=lambda x: x.version_tuple, reverse=True)
        
        self.installations = installations
        if installations:
            self.default_installation = installations[0]
        
        return installations
    
    def _check_path_blender(self) -> Optional[BlenderInstallation]:
        """Check if 'blender' is in PATH"""
        try:
            result = subprocess.run(
                ['blender', '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                # Parse version from output
                version_info = self._parse_version_output(result.stdout)
                if version_info:
                    # Find full path
                    which_cmd = 'where' if platform.system() == 'Windows' else 'which'
                    path_result = subprocess.run(
                        [which_cmd, 'blender'],
                        capture_output=True,
                        text=True
                    )
                    
                    if path_result.returncode == 0:
                        blender_path = Path(path_result.stdout.strip().split('\n')[0])
                        return BlenderInstallation(
                            path=blender_path,
                            **version_info
                        )
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        return None
    
    def _probe_installation(self, blender_path: Path) -> Optional[BlenderInstallation]:
        """Probe a Blender executable for version info"""
        try:
            result = subprocess.run(
                [str(blender_path), '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                version_info = self._parse_version_output(result.stdout)
                if version_info:
                    return BlenderInstallation(
                        path=blender_path,
                        **version_info
                    )
        except (subprocess.TimeoutExpired, FileNotFoundError, PermissionError):
            pass
        
        return None
    
    def _parse_version_output(self, output: str) -> Optional[Dict]:
        """Parse Blender version output"""
        # Example output:
        # Blender 3.6.5
        # Build: 2023-10-31 00:00:00
        # Hash: abcdef123456
        # Python: 3.10.13
        
        lines = output.strip().split('\n')
        if not lines:
            return None
        
        # Parse version line
        version_match = re.search(r'Blender\s+([\d.]+)', lines[0])
        if not version_match:
            return None
        
        version_str = version_match.group(1)
        version_parts = [int(x) for x in version_str.split('.')]
        
        # Pad to 3 parts
        while len(version_parts) < 3:
            version_parts.append(0)
        
        version_tuple = tuple(version_parts[:3])
        
        # Parse build info
        build_date = None
        build_hash = None
        python_version = None
        
        for line in lines[1:]:
            if 'build' in line.lower():
                date_match = re.search(r'(\d{4}-\d{2}-\d{2})', line)
                if date_match:
                    build_date = date_match.group(1)
            
            if 'hash' in line.lower():
                hash_match = re.search(r'([a-f0-9]{7,})', line)
                if hash_match:
                    build_hash = hash_match.group(1)
            
            if 'python' in line.lower():
                py_match = re.search(r'(\d+\.\d+\.\d+)', line)
                if py_match:
                    python_version = py_match.group(1)
        
        # Feature detection based on version
        major, minor = version_tuple[0], version_tuple[1]
        
        supports_cycles_x = (major == 3 and minor >= 0) or major >= 4
        supports_eevee_next = (major == 4 and minor >= 0)
        supports_geometry_nodes_3 = (major == 3 and minor >= 4) or major >= 4
        
        return {
            'version': version_str,
            'version_tuple': version_tuple,
            'build_date': build_date,
            'build_hash': build_hash,
            'python_version': python_version,
            'supports_cycles_x': supports_cycles_x,
            'supports_eevee_next': supports_eevee_next,
            'supports_geometry_nodes_3': supports_geometry_nodes_3
        }
    
    def get_best_installation(
        self,
        min_version: Optional[Tuple[int, int, int]] = None,
        prefer_latest: bool = True
    ) -> Optional[BlenderInstallation]:
        """Get best available installation"""
        if not self.installations:
            self.find_installations()
        
        if not self.installations:
            return None
        
        candidates = self.installations
        
        # Filter by minimum version
        if min_version:
            candidates = [i for i in candidates if i.version_tuple >= min_version]
        
        if not candidates:
            return None
        
        if prefer_latest:
            return candidates[0]  # Already sorted newest first
        else:
            return candidates[-1]
    
    def check_compatibility(
        self,
        required_features: List[str],
        installation: Optional[BlenderInstallation] = None
    ) -> Tuple[bool, List[str]]:
        """
        Check if installation supports required features.
        
        Returns: (compatible, missing_features)
        """
        if installation is None:
            installation = self.default_installation
        
        if installation is None:
            return False, required_features
        
        feature_map = {
            'cycles_x': installation.supports_cycles_x,
            'eevee_next': installation.supports_eevee_next,
            'geometry_nodes_3': installation.supports_geometry_nodes_3,
            'modern_api': installation.is_modern,
        }
        
        missing = []
        for feature in required_features:
            if feature in feature_map and not feature_map[feature]:
                missing.append(feature)
        
        return len(missing) == 0, missing
    
    def get_api_compatibility_script(self, version_tuple: Tuple[int, int, int]) -> str:
        """Generate compatibility shim script for specific version"""
        major, minor = version_tuple[0], version_tuple[1]
        
        compat_script = "# Compatibility shims\n"
        
        # Blender 2.x compatibility
        if major == 2:
            compat_script += """
# Blender 2.x compatibility
import bpy

# Object.hide_viewport vs hide
if not hasattr(bpy.types.Object, 'hide_viewport'):
    bpy.types.Object.hide_viewport = property(
        lambda self: self.hide,
        lambda self, value: setattr(self, 'hide', value)
    )
"""
        
        # Blender 3.x compatibility
        if major == 3 and minor < 4:
            compat_script += """
# Pre-3.4 geometry nodes compatibility
# Add shims for new node types if needed
"""
        
        return compat_script
    
    def generate_version_report(self) -> str:
        """Generate human-readable version report"""
        if not self.installations:
            self.find_installations()
        
        if not self.installations:
            return "No Blender installations found."
        
        report = f"Found {len(self.installations)} Blender installation(s):\n\n"
        
        for i, install in enumerate(self.installations, 1):
            is_default = install == self.default_installation
            report += f"{i}. Blender {install.version}"
            if is_default:
                report += " [DEFAULT]"
            report += f"\n   Path: {install.path}\n"
            
            if install.build_date:
                report += f"   Build: {install.build_date}\n"
            
            if install.python_version:
                report += f"   Python: {install.python_version}\n"
            
            # Features
            features = []
            if install.supports_cycles_x:
                features.append("Cycles X")
            if install.supports_eevee_next:
                features.append("EEVEE Next")
            if install.supports_geometry_nodes_3:
                features.append("Geometry Nodes 3.0+")
            
            if features:
                report += f"   Features: {', '.join(features)}\n"
            
            report += "\n"
        
        return report


__all__ = ['BlenderVersionManager', 'BlenderInstallation', 'BlenderVersion']
