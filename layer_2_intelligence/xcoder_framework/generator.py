"""
🔧 XCODER Code & Project Generator
===================================

Generates Swift code, Xcode projects, and all supporting files.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from pathlib import Path
import json
import uuid
import plistlib
from datetime import datetime

from .models import (
    TargetProject, CodeUnit, XcodeProject,
    PlatformType, LanguageType, UIFramework,
    XcodeConfig, BuildConfig, PortingConfig
)


# =============================================================================
# SWIFT CODE GENERATOR
# =============================================================================

class SwiftCodeGenerator:
    """
    Generates Swift code structures from specifications.
    """
    
    def __init__(
        self,
        indent: str = "    ",
        swift_version: str = "5.9",
    ):
        self.indent = indent
        self.swift_version = swift_version
    
    def generate_model(
        self,
        name: str,
        properties: List[Dict[str, str]],
        use_codable: bool = True,
        use_observable: bool = False,
    ) -> str:
        """
        Generate a Swift model/struct.
        
        Args:
            name: Model name
            properties: List of {"name": "...", "type": "...", "default": "..."}
            use_codable: Add Codable conformance
            use_observable: Add @Observable macro (iOS 17+)
        """
        lines = []
        
        # Imports
        lines.append("import Foundation")
        if use_observable:
            lines.append("import Observation")
        lines.append("")
        
        # Model declaration
        if use_observable:
            lines.append("@Observable")
        
        protocols = []
        if use_codable:
            protocols.append("Codable")
        if not use_observable:
            protocols.append("Identifiable")
        
        protocol_str = f": {', '.join(protocols)}" if protocols else ""
        lines.append(f"class {name}{protocol_str} {{")
        
        # ID property for Identifiable
        if not use_observable:
            lines.append(f"{self.indent}let id = UUID()")
        
        # Properties
        for prop in properties:
            prop_name = prop["name"]
            prop_type = prop["type"]
            default = prop.get("default", "")
            
            if default:
                lines.append(f"{self.indent}var {prop_name}: {prop_type} = {default}")
            else:
                lines.append(f"{self.indent}var {prop_name}: {prop_type}")
        
        lines.append("")
        
        # Initializer
        init_params = ", ".join(
            f"{p['name']}: {p['type']}" + (f" = {p['default']}" if p.get('default') else "")
            for p in properties
        )
        lines.append(f"{self.indent}init({init_params}) {{")
        for prop in properties:
            lines.append(f"{self.indent}{self.indent}self.{prop['name']} = {prop['name']}")
        lines.append(f"{self.indent}}}")
        
        lines.append("}")
        
        return "\n".join(lines)
    
    def generate_view(
        self,
        name: str,
        body_content: str = "Text(\"Hello, World!\")",
        state_properties: List[Dict[str, str]] = None,
        bindings: List[str] = None,
    ) -> str:
        """
        Generate a SwiftUI view.
        
        Args:
            name: View name
            body_content: Content of the body
            state_properties: @State properties
            bindings: @Binding properties
        """
        lines = []
        
        lines.append("import SwiftUI")
        lines.append("")
        lines.append(f"struct {name}: View {{")
        
        # State properties
        if state_properties:
            for prop in state_properties:
                lines.append(f"{self.indent}@State private var {prop['name']}: {prop['type']} = {prop.get('default', prop['type'] + '()')}")
        
        # Binding properties
        if bindings:
            for binding in bindings:
                lines.append(f"{self.indent}@Binding var {binding}")
        
        if state_properties or bindings:
            lines.append("")
        
        # Body
        lines.append(f"{self.indent}var body: some View {{")
        
        # Indent body content
        for line in body_content.splitlines():
            lines.append(f"{self.indent}{self.indent}{line}")
        
        lines.append(f"{self.indent}}}")
        lines.append("}")
        lines.append("")
        
        # Preview
        lines.append(f"#Preview {{")
        lines.append(f"{self.indent}{name}()")
        lines.append("}")
        
        return "\n".join(lines)
    
    def generate_viewmodel(
        self,
        name: str,
        properties: List[Dict[str, str]],
        methods: List[Dict[str, str]] = None,
    ) -> str:
        """
        Generate an Observable ViewModel.
        
        Args:
            name: ViewModel name
            properties: Published properties
            methods: Method signatures and bodies
        """
        lines = []
        
        lines.append("import Foundation")
        lines.append("import Observation")
        lines.append("")
        lines.append("@Observable")
        lines.append(f"final class {name} {{")
        
        # Properties
        for prop in properties:
            default = prop.get("default", "")
            if default:
                lines.append(f"{self.indent}var {prop['name']}: {prop['type']} = {default}")
            else:
                lines.append(f"{self.indent}var {prop['name']}: {prop['type']}")
        
        lines.append("")
        
        # Methods
        if methods:
            for method in methods:
                is_async = method.get("async", False)
                async_str = "async " if is_async else ""
                throws_str = "throws " if method.get("throws", False) else ""
                return_type = method.get("returns", "")
                return_str = f" -> {return_type}" if return_type else ""
                
                lines.append(f"{self.indent}func {method['name']}() {async_str}{throws_str}{return_str}{{")
                body = method.get("body", "// TODO: Implement")
                for line in body.splitlines():
                    lines.append(f"{self.indent}{self.indent}{line}")
                lines.append(f"{self.indent}}}")
                lines.append("")
        
        lines.append("}")
        
        return "\n".join(lines)
    
    def generate_service(
        self,
        name: str,
        base_url: str = "",
        endpoints: List[Dict[str, Any]] = None,
    ) -> str:
        """
        Generate a network service class.
        """
        lines = []
        
        lines.append("import Foundation")
        lines.append("")
        lines.append(f"actor {name} {{")
        lines.append(f'{self.indent}static let shared = {name}()')
        lines.append("")
        
        if base_url:
            lines.append(f'{self.indent}private let baseURL = URL(string: "{base_url}")!')
        
        lines.append(f"{self.indent}private let session: URLSession")
        lines.append(f"{self.indent}private let decoder = JSONDecoder()")
        lines.append("")
        
        # Initializer
        lines.append(f"{self.indent}init(session: URLSession = .shared) {{")
        lines.append(f"{self.indent}{self.indent}self.session = session")
        lines.append(f"{self.indent}{self.indent}decoder.keyDecodingStrategy = .convertFromSnakeCase")
        lines.append(f"{self.indent}}}")
        lines.append("")
        
        # Endpoints
        if endpoints:
            for endpoint in endpoints:
                method_name = endpoint.get("name", "fetch")
                return_type = endpoint.get("returns", "Data")
                path = endpoint.get("path", "/")
                http_method = endpoint.get("method", "GET")
                
                lines.append(f"{self.indent}func {method_name}() async throws -> {return_type} {{")
                lines.append(f'{self.indent}{self.indent}let url = baseURL.appendingPathComponent("{path}")')
                lines.append(f"{self.indent}{self.indent}var request = URLRequest(url: url)")
                lines.append(f'{self.indent}{self.indent}request.httpMethod = "{http_method}"')
                lines.append(f"{self.indent}{self.indent}")
                lines.append(f"{self.indent}{self.indent}let (data, response) = try await session.data(for: request)")
                lines.append(f"{self.indent}{self.indent}")
                lines.append(f"{self.indent}{self.indent}guard let httpResponse = response as? HTTPURLResponse,")
                lines.append(f"{self.indent}{self.indent}      (200...299).contains(httpResponse.statusCode) else {{")
                lines.append(f"{self.indent}{self.indent}{self.indent}throw URLError(.badServerResponse)")
                lines.append(f"{self.indent}{self.indent}}}")
                lines.append(f"{self.indent}{self.indent}")
                lines.append(f"{self.indent}{self.indent}return try decoder.decode({return_type}.self, from: data)")
                lines.append(f"{self.indent}}}")
                lines.append("")
        
        lines.append("}")
        
        return "\n".join(lines)
    
    def generate_app_entry(
        self,
        app_name: str,
        main_view: str = "ContentView",
    ) -> str:
        """Generate the @main App entry point."""
        return f'''import SwiftUI

@main
struct {app_name}App: App {{
    var body: some Scene {{
        WindowGroup {{
            {main_view}()
        }}
    }}
}}
'''


# =============================================================================
# UI CODE GENERATOR
# =============================================================================

class UICodeGenerator:
    """
    Generates SwiftUI or UIKit view code.
    """
    
    def __init__(
        self,
        framework: UIFramework = UIFramework.SWIFTUI,
        indent: str = "    ",
    ):
        self.framework = framework
        self.indent = indent
    
    def generate_navigation_view(
        self,
        name: str,
        title: str,
        items: List[Dict[str, str]],
    ) -> str:
        """Generate a navigation list view."""
        if self.framework == UIFramework.SWIFTUI:
            return self._generate_swiftui_nav(name, title, items)
        else:
            return self._generate_uikit_nav(name, title, items)
    
    def _generate_swiftui_nav(
        self,
        name: str,
        title: str,
        items: List[Dict[str, str]],
    ) -> str:
        lines = [
            "import SwiftUI",
            "",
            f"struct {name}: View {{",
            f"{self.indent}var body: some View {{",
            f"{self.indent}{self.indent}NavigationStack {{",
            f"{self.indent}{self.indent}{self.indent}List {{",
        ]
        
        for item in items:
            destination = item.get("destination", "DetailView()")
            label = item.get("label", "Item")
            lines.append(f'{self.indent}{self.indent}{self.indent}{self.indent}NavigationLink("{label}") {{')
            lines.append(f"{self.indent}{self.indent}{self.indent}{self.indent}{self.indent}{destination}")
            lines.append(f"{self.indent}{self.indent}{self.indent}{self.indent}}}")
        
        lines.extend([
            f"{self.indent}{self.indent}{self.indent}}}",
            f'{self.indent}{self.indent}{self.indent}.navigationTitle("{title}")',
            f"{self.indent}{self.indent}}}",
            f"{self.indent}}}",
            "}",
        ])
        
        return "\n".join(lines)
    
    def _generate_uikit_nav(
        self,
        name: str,
        title: str,
        items: List[Dict[str, str]],
    ) -> str:
        return f'''import UIKit

class {name}: UITableViewController {{
    
    private let items = {[i.get("label", "Item") for i in items]}
    
    override func viewDidLoad() {{
        super.viewDidLoad()
        title = "{title}"
        tableView.register(UITableViewCell.self, forCellReuseIdentifier: "Cell")
    }}
    
    override func tableView(_ tableView: UITableView, numberOfRowsInSection section: Int) -> Int {{
        return items.count
    }}
    
    override func tableView(_ tableView: UITableView, cellForRowAt indexPath: IndexPath) -> UITableViewCell {{
        let cell = tableView.dequeueReusableCell(withIdentifier: "Cell", for: indexPath)
        cell.textLabel?.text = items[indexPath.row]
        return cell
    }}
}}
'''
    
    def generate_form_view(
        self,
        name: str,
        fields: List[Dict[str, str]],
    ) -> str:
        """Generate a form view with input fields."""
        lines = [
            "import SwiftUI",
            "",
            f"struct {name}: View {{",
        ]
        
        # State properties for each field
        for field in fields:
            field_name = field["name"]
            field_type = field.get("type", "String")
            default = '""' if field_type == "String" else "false" if field_type == "Bool" else "0"
            lines.append(f'{self.indent}@State private var {field_name}: {field_type} = {default}')
        
        lines.extend([
            "",
            f"{self.indent}var body: some View {{",
            f"{self.indent}{self.indent}Form {{",
        ])
        
        for field in fields:
            field_name = field["name"]
            field_type = field.get("type", "String")
            label = field.get("label", field_name.capitalize())
            
            if field_type == "String":
                lines.append(f'{self.indent}{self.indent}{self.indent}TextField("{label}", text: ${field_name})')
            elif field_type == "Bool":
                lines.append(f'{self.indent}{self.indent}{self.indent}Toggle("{label}", isOn: ${field_name})')
            elif field_type in ["Int", "Double"]:
                lines.append(f'{self.indent}{self.indent}{self.indent}Stepper("{label}: \\({field_name})", value: ${field_name})')
        
        lines.extend([
            f"{self.indent}{self.indent}}}",
            f"{self.indent}}}",
            "}",
        ])
        
        return "\n".join(lines)
    
    def generate_detail_view(
        self,
        name: str,
        model_name: str,
        properties: List[str],
    ) -> str:
        """Generate a detail view for a model."""
        return f'''import SwiftUI

struct {name}: View {{
    let item: {model_name}
    
    var body: some View {{
        ScrollView {{
            VStack(alignment: .leading, spacing: 16) {{
{chr(10).join(f'                LabeledContent("{p.capitalize()}", value: String(describing: item.{p}))' for p in properties)}
            }}
            .padding()
        }}
        .navigationTitle("Details")
    }}
}}
'''


# =============================================================================
# ASSET CATALOG GENERATOR
# =============================================================================

class AssetCatalogGenerator:
    """
    Generates Xcode Asset Catalogs (.xcassets).
    """
    
    def __init__(self, output_path: Path):
        self.output_path = Path(output_path)
    
    def create_asset_catalog(self, name: str = "Assets") -> Path:
        """Create base asset catalog structure."""
        catalog_path = self.output_path / f"{name}.xcassets"
        catalog_path.mkdir(parents=True, exist_ok=True)
        
        # Create Contents.json
        contents = {
            "info": {
                "author": "xcode",
                "version": 1
            }
        }
        (catalog_path / "Contents.json").write_text(json.dumps(contents, indent=2))
        
        return catalog_path
    
    def add_app_icon(self, catalog_path: Path) -> Path:
        """Add AppIcon imageset."""
        icon_path = catalog_path / "AppIcon.appiconset"
        icon_path.mkdir(exist_ok=True)
        
        contents = {
            "images": [
                {"idiom": "universal", "platform": "ios", "size": "1024x1024"}
            ],
            "info": {"author": "xcode", "version": 1}
        }
        (icon_path / "Contents.json").write_text(json.dumps(contents, indent=2))
        
        return icon_path
    
    def add_color(self, catalog_path: Path, name: str, hex_color: str) -> Path:
        """Add a color to the asset catalog."""
        color_path = catalog_path / f"{name}.colorset"
        color_path.mkdir(exist_ok=True)
        
        # Parse hex color
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16) / 255
        g = int(hex_color[2:4], 16) / 255
        b = int(hex_color[4:6], 16) / 255
        
        contents = {
            "colors": [
                {
                    "color": {
                        "color-space": "srgb",
                        "components": {
                            "red": f"{r:.3f}",
                            "green": f"{g:.3f}",
                            "blue": f"{b:.3f}",
                            "alpha": "1.000"
                        }
                    },
                    "idiom": "universal"
                }
            ],
            "info": {"author": "xcode", "version": 1}
        }
        (color_path / "Contents.json").write_text(json.dumps(contents, indent=2))
        
        return color_path
    
    def add_image(
        self,
        catalog_path: Path,
        name: str,
        source_image: Optional[Path] = None,
    ) -> Path:
        """Add an imageset to the catalog."""
        image_path = catalog_path / f"{name}.imageset"
        image_path.mkdir(exist_ok=True)
        
        contents = {
            "images": [
                {"idiom": "universal", "scale": "1x"},
                {"idiom": "universal", "scale": "2x"},
                {"idiom": "universal", "scale": "3x"}
            ],
            "info": {"author": "xcode", "version": 1}
        }
        
        if source_image and source_image.exists():
            import shutil
            dest = image_path / source_image.name
            shutil.copy(source_image, dest)
            contents["images"][0]["filename"] = source_image.name
        
        (image_path / "Contents.json").write_text(json.dumps(contents, indent=2))
        
        return image_path


# =============================================================================
# INFO.PLIST GENERATOR
# =============================================================================

class InfoPlistGenerator:
    """
    Generates Info.plist files for iOS/macOS apps.
    """
    
    @staticmethod
    def generate(
        bundle_name: str,
        bundle_identifier: str,
        version: str = "1.0",
        build: str = "1",
        platform: PlatformType = PlatformType.IOS,
        capabilities: List[str] = None,
    ) -> Dict[str, Any]:
        """Generate Info.plist dictionary."""
        plist = {
            "CFBundleDevelopmentRegion": "$(DEVELOPMENT_LANGUAGE)",
            "CFBundleExecutable": "$(EXECUTABLE_NAME)",
            "CFBundleIdentifier": "$(PRODUCT_BUNDLE_IDENTIFIER)",
            "CFBundleInfoDictionaryVersion": "6.0",
            "CFBundleName": "$(PRODUCT_NAME)",
            "CFBundlePackageType": "$(PRODUCT_BUNDLE_PACKAGE_TYPE)",
            "CFBundleShortVersionString": version,
            "CFBundleVersion": build,
        }
        
        if platform == PlatformType.IOS:
            plist.update({
                "UIApplicationSceneManifest": {
                    "UIApplicationSupportsMultipleScenes": True,
                },
                "UILaunchScreen": {},
                "UISupportedInterfaceOrientations": [
                    "UIInterfaceOrientationPortrait",
                    "UIInterfaceOrientationLandscapeLeft",
                    "UIInterfaceOrientationLandscapeRight",
                ],
                "UISupportedInterfaceOrientations~ipad": [
                    "UIInterfaceOrientationPortrait",
                    "UIInterfaceOrientationPortraitUpsideDown",
                    "UIInterfaceOrientationLandscapeLeft",
                    "UIInterfaceOrientationLandscapeRight",
                ],
            })
        elif platform == PlatformType.MACOS:
            plist.update({
                "LSMinimumSystemVersion": "$(MACOSX_DEPLOYMENT_TARGET)",
                "NSMainStoryboardFile": "Main",
                "NSPrincipalClass": "NSApplication",
            })
        
        # Add capability-related keys
        if capabilities:
            if "camera" in capabilities:
                plist["NSCameraUsageDescription"] = "This app needs camera access."
            if "photos" in capabilities:
                plist["NSPhotoLibraryUsageDescription"] = "This app needs photo library access."
            if "location" in capabilities:
                plist["NSLocationWhenInUseUsageDescription"] = "This app needs location access."
            if "microphone" in capabilities:
                plist["NSMicrophoneUsageDescription"] = "This app needs microphone access."
            if "bluetooth" in capabilities:
                plist["NSBluetoothAlwaysUsageDescription"] = "This app needs Bluetooth access."
        
        return plist
    
    @staticmethod
    def write(plist: Dict[str, Any], path: Path):
        """Write Info.plist to file."""
        with open(path, "wb") as f:
            plistlib.dump(plist, f)


# =============================================================================
# XCODE PROJECT GENERATOR
# =============================================================================

class XcodeProjectGenerator:
    """
    Generates complete Xcode project structure.
    
    Example:
        generator = XcodeProjectGenerator(
            output_path=Path("./output"),
            config=XcodeConfig(
                project_name="MyApp",
                bundle_identifier="com.example.myapp",
            )
        )
        
        project = generator.generate(code_units)
    """
    
    def __init__(
        self,
        output_path: Path,
        config: XcodeConfig,
        porting_config: Optional[PortingConfig] = None,
    ):
        self.output_path = Path(output_path)
        self.config = config
        self.porting_config = porting_config or PortingConfig()
        
        # Generators
        self.swift_gen = SwiftCodeGenerator(swift_version=self.porting_config.swift_version)
        self.ui_gen = UICodeGenerator(framework=self.porting_config.target_ui)
        self.asset_gen = AssetCatalogGenerator(self.output_path)
    
    def generate(
        self,
        code_units: List[CodeUnit],
        dependencies: List[Dict[str, str]] = None,
    ) -> TargetProject:
        """
        Generate complete Xcode project.
        
        Args:
            code_units: Translated Swift code units
            dependencies: Swift Package Manager dependencies
        """
        project_name = self.config.project_name or "App"
        
        # Create project directory structure
        project_root = self.output_path / project_name
        project_root.mkdir(parents=True, exist_ok=True)
        
        sources_dir = project_root / project_name
        sources_dir.mkdir(exist_ok=True)
        
        # Create target project
        target = TargetProject(
            name=project_name,
            bundle_identifier=self.config.bundle_identifier or f"com.example.{project_name.lower()}",
            path=project_root,
            platform=self.porting_config.target_platform,
            platforms=self.porting_config.target_platforms,
            deployment_target=self.porting_config.deployment_target,
            swift_version=self.porting_config.swift_version,
            ui_framework=self.porting_config.target_ui,
            generated_at=datetime.now(),
        )
        
        # Write code units
        for unit in code_units:
            file_path = sources_dir / unit.name
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(unit.content)
            target.code_units.append(unit)
        
        # Generate App entry point if not exists
        if not any(u.name.endswith("App.swift") for u in code_units):
            app_content = self.swift_gen.generate_app_entry(project_name)
            app_path = sources_dir / f"{project_name}App.swift"
            app_path.write_text(app_content)
        
        # Generate ContentView if not exists
        if not any("ContentView" in u.name for u in code_units):
            content_view = self.swift_gen.generate_view(
                "ContentView",
                body_content='Text("Welcome to " + project_name)'
            )
            (sources_dir / "ContentView.swift").write_text(content_view)
        
        # Create Asset Catalog
        assets_path = self.asset_gen.create_asset_catalog()
        self.asset_gen.add_app_icon(assets_path)
        self.asset_gen.add_color(assets_path, "AccentColor", "#007AFF")
        
        # Create Info.plist
        info_plist = InfoPlistGenerator.generate(
            bundle_name=project_name,
            bundle_identifier=target.bundle_identifier,
            version=self.config.version,
            build=self.config.build_number,
            platform=target.platform,
            capabilities=self.config.capabilities,
        )
        InfoPlistGenerator.write(info_plist, sources_dir / "Info.plist")
        
        # Create Package.swift for dependencies
        if dependencies:
            target.spm_packages = dependencies
            self._generate_package_swift(project_root, project_name, dependencies)
        
        # Create .xcodeproj structure
        xcodeproj_path = self._generate_xcodeproj(project_root, project_name, target)
        target.xcodeproj_path = xcodeproj_path
        
        return target
    
    def _generate_package_swift(
        self,
        project_root: Path,
        project_name: str,
        dependencies: List[Dict[str, str]],
    ):
        """Generate Package.swift for SPM dependencies."""
        deps_str = ",\n        ".join(
            f'.package(url: "https://github.com/{d["repo"]}", from: "{d.get("version", "1.0.0")}")'
            for d in dependencies
        )
        
        targets_deps = ",\n                ".join(
            f'.product(name: "{d["name"]}", package: "{d["repo"].split("/")[-1]}")'
            for d in dependencies
        )
        
        package_swift = f'''// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "{project_name}",
    platforms: [
        .iOS(.v17),
        .macOS(.v14)
    ],
    dependencies: [
        {deps_str}
    ],
    targets: [
        .target(
            name: "{project_name}",
            dependencies: [
                {targets_deps}
            ]
        ),
    ]
)
'''
        (project_root / "Package.swift").write_text(package_swift)
    
    def _generate_xcodeproj(
        self,
        project_root: Path,
        project_name: str,
        target: TargetProject,
    ) -> Path:
        """
        Generate .xcodeproj structure.
        
        Note: This creates a minimal project.pbxproj. For production use,
        consider using tools like XcodeGen or Tuist.
        """
        xcodeproj = project_root / f"{project_name}.xcodeproj"
        xcodeproj.mkdir(exist_ok=True)
        
        # Generate a minimal project.pbxproj
        # In production, you'd use a proper PBX file generator
        pbxproj = self._generate_minimal_pbxproj(project_name, target)
        (xcodeproj / "project.pbxproj").write_text(pbxproj)
        
        return xcodeproj
    
    def _generate_minimal_pbxproj(self, project_name: str, target: TargetProject) -> str:
        """Generate minimal project.pbxproj content."""
        # Generate UUIDs for PBX objects
        def uuid():
            return str(uuid.uuid4()).replace("-", "").upper()[:24]
        
        root_uuid = uuid()
        main_group_uuid = uuid()
        sources_group_uuid = uuid()
        target_uuid = uuid()
        build_config_list_uuid = uuid()
        debug_config_uuid = uuid()
        release_config_uuid = uuid()
        
        deployment_target = target.deployment_target
        
        return f'''// !$*UTF8*$!
{{
    archiveVersion = 1;
    classes = {{
    }};
    objectVersion = 56;
    objects = {{
        {root_uuid} /* Project object */ = {{
            isa = PBXProject;
            buildConfigurationList = {build_config_list_uuid};
            compatibilityVersion = "Xcode 14.0";
            developmentRegion = en;
            hasScannedForEncodings = 0;
            knownRegions = (en, Base);
            mainGroup = {main_group_uuid};
            productRefGroup = {main_group_uuid};
            projectDirPath = "";
            projectRoot = "";
            targets = ({target_uuid});
        }};
        
        {main_group_uuid} = {{
            isa = PBXGroup;
            children = ({sources_group_uuid});
            sourceTree = "<group>";
        }};
        
        {sources_group_uuid} = {{
            isa = PBXGroup;
            children = ();
            path = {project_name};
            sourceTree = "<group>";
        }};
        
        {target_uuid} = {{
            isa = PBXNativeTarget;
            buildConfigurationList = {build_config_list_uuid};
            name = {project_name};
            productName = {project_name};
            productType = "com.apple.product-type.application";
        }};
        
        {build_config_list_uuid} = {{
            isa = XCConfigurationList;
            buildConfigurations = ({debug_config_uuid}, {release_config_uuid});
        }};
        
        {debug_config_uuid} = {{
            isa = XCBuildConfiguration;
            buildSettings = {{
                INFOPLIST_FILE = "{project_name}/Info.plist";
                IPHONEOS_DEPLOYMENT_TARGET = {deployment_target};
                PRODUCT_BUNDLE_IDENTIFIER = "{target.bundle_identifier}";
                PRODUCT_NAME = "$(TARGET_NAME)";
                SWIFT_VERSION = 5.0;
            }};
            name = Debug;
        }};
        
        {release_config_uuid} = {{
            isa = XCBuildConfiguration;
            buildSettings = {{
                INFOPLIST_FILE = "{project_name}/Info.plist";
                IPHONEOS_DEPLOYMENT_TARGET = {deployment_target};
                PRODUCT_BUNDLE_IDENTIFIER = "{target.bundle_identifier}";
                PRODUCT_NAME = "$(TARGET_NAME)";
                SWIFT_VERSION = 5.0;
            }};
            name = Release;
        }};
    }};
    rootObject = {root_uuid};
}}
'''
