"""
📚 XCODER Knowledge Base
=========================

Reference data for Xcode, Swift, and iOS development.
Used by the translator and agent for intelligent porting.
"""

# =============================================================================
# SWIFT LANGUAGE REFERENCE
# =============================================================================

SWIFT_KEYWORDS = {
    # Declarations
    "class", "struct", "enum", "protocol", "extension",
    "func", "var", "let", "typealias", "associatedtype",
    "init", "deinit", "subscript", "operator", "precedencegroup",
    
    # Modifiers
    "public", "private", "fileprivate", "internal", "open",
    "static", "final", "override", "mutating", "nonmutating",
    "lazy", "weak", "unowned", "dynamic", "optional", "required",
    "convenience", "indirect", "infix", "prefix", "postfix",
    
    # Statements
    "if", "else", "guard", "switch", "case", "default",
    "for", "in", "while", "repeat", "break", "continue",
    "fallthrough", "return", "throw", "defer",
    
    # Expressions
    "as", "is", "try", "catch", "throws", "rethrows",
    "await", "async", "actor", "nonisolated", "isolated",
    
    # Types
    "Any", "Self", "some", "nil", "true", "false",
    
    # Context
    "self", "super", "Type", "Protocol",
    
    # Attributes
    "@available", "@discardableResult", "@escaping",
    "@autoclosure", "@inlinable", "@usableFromInline",
    "@objc", "@objcMembers", "@nonobjc",
    "@main", "@MainActor", "@Sendable",
    "@State", "@Binding", "@ObservedObject",
    "@Environment", "@EnvironmentObject",
    "@Published", "@Observable", "@Model",
}

SWIFT_STANDARD_TYPES = {
    # Numeric
    "Int", "Int8", "Int16", "Int32", "Int64",
    "UInt", "UInt8", "UInt16", "UInt32", "UInt64",
    "Float", "Float16", "Double", "Decimal",
    
    # Text
    "String", "Character", "Substring",
    
    # Boolean
    "Bool",
    
    # Collections
    "Array", "Dictionary", "Set",
    "ArraySlice", "ContiguousArray",
    
    # Optional
    "Optional", "Result",
    
    # Other
    "Void", "Never", "Any", "AnyObject",
    "Data", "Date", "URL", "UUID",
    "Range", "ClosedRange", "PartialRangeFrom", "PartialRangeThrough",
}

# =============================================================================
# APPLE FRAMEWORKS REFERENCE
# =============================================================================

APPLE_FRAMEWORKS = {
    # UI Frameworks
    "SwiftUI": {
        "import": "import SwiftUI",
        "description": "Declarative UI framework",
        "min_ios": "13.0",
        "views": ["View", "Text", "Image", "Button", "Toggle", "Slider",
                  "List", "NavigationStack", "TabView", "Form", "Section"],
    },
    "UIKit": {
        "import": "import UIKit",
        "description": "Traditional iOS UI framework",
        "min_ios": "2.0",
        "views": ["UIView", "UILabel", "UIButton", "UIImageView",
                  "UITableView", "UICollectionView", "UINavigationController"],
    },
    "AppKit": {
        "import": "import AppKit",
        "description": "macOS UI framework",
        "min_macos": "10.0",
        "views": ["NSView", "NSWindow", "NSButton", "NSTextField"],
    },
    
    # Foundation
    "Foundation": {
        "import": "import Foundation",
        "description": "Core utilities, data types, collections",
        "classes": ["Date", "Data", "URL", "URLSession", "JSONEncoder",
                    "JSONDecoder", "FileManager", "UserDefaults"],
    },
    
    # Data
    "CoreData": {
        "import": "import CoreData",
        "description": "Object graph and persistence",
        "min_ios": "3.0",
    },
    "SwiftData": {
        "import": "import SwiftData",
        "description": "Swift-native persistence (iOS 17+)",
        "min_ios": "17.0",
        "macros": ["@Model", "@Query"],
    },
    
    # Graphics
    "CoreGraphics": {
        "import": "import CoreGraphics",
        "description": "2D graphics rendering",
    },
    "CoreImage": {
        "import": "import CoreImage",
        "description": "Image processing",
    },
    "Metal": {
        "import": "import Metal",
        "description": "GPU programming",
    },
    
    # Media
    "AVFoundation": {
        "import": "import AVFoundation",
        "description": "Audio/video playback and recording",
    },
    "PhotosUI": {
        "import": "import PhotosUI",
        "description": "Photo library access",
    },
    
    # ML/Vision
    "CoreML": {
        "import": "import CoreML",
        "description": "Machine learning inference",
    },
    "Vision": {
        "import": "import Vision",
        "description": "Computer vision",
    },
    "NaturalLanguage": {
        "import": "import NaturalLanguage",
        "description": "Natural language processing",
    },
    
    # Networking
    "Network": {
        "import": "import Network",
        "description": "Low-level networking",
    },
    
    # AR/VR
    "ARKit": {
        "import": "import ARKit",
        "description": "Augmented reality",
    },
    "RealityKit": {
        "import": "import RealityKit",
        "description": "3D content and AR",
    },
    
    # Games
    "SpriteKit": {
        "import": "import SpriteKit",
        "description": "2D game framework",
    },
    "SceneKit": {
        "import": "import SceneKit",
        "description": "3D game framework",
    },
    "GameKit": {
        "import": "import GameKit",
        "description": "Game Center integration",
    },
    
    # System
    "Combine": {
        "import": "import Combine",
        "description": "Reactive programming",
    },
    "Observation": {
        "import": "import Observation",
        "description": "Observable macro (iOS 17+)",
        "min_ios": "17.0",
    },
    "Accelerate": {
        "import": "import Accelerate",
        "description": "High-performance math",
    },
}

# =============================================================================
# SWIFTUI VIEWS REFERENCE
# =============================================================================

SWIFTUI_VIEWS = {
    # Text
    "Text": "Text(\"content\")",
    "Label": "Label(\"Title\", systemImage: \"star\")",
    "TextField": "TextField(\"Placeholder\", text: $value)",
    "SecureField": "SecureField(\"Password\", text: $password)",
    "TextEditor": "TextEditor(text: $content)",
    
    # Images
    "Image": "Image(systemName: \"star.fill\")",
    "AsyncImage": "AsyncImage(url: URL(string: \"...\"))",
    
    # Buttons
    "Button": "Button(\"Title\") { action() }",
    "Link": "Link(\"Title\", destination: URL(string: \"...\")!)",
    "Menu": "Menu(\"Options\") { /* items */ }",
    
    # Controls
    "Toggle": "Toggle(\"Label\", isOn: $value)",
    "Slider": "Slider(value: $value, in: 0...100)",
    "Stepper": "Stepper(\"Value: \\(count)\", value: $count)",
    "Picker": "Picker(\"Select\", selection: $selection) { /* options */ }",
    "DatePicker": "DatePicker(\"Date\", selection: $date)",
    "ColorPicker": "ColorPicker(\"Color\", selection: $color)",
    
    # Layout
    "VStack": "VStack { /* content */ }",
    "HStack": "HStack { /* content */ }",
    "ZStack": "ZStack { /* content */ }",
    "LazyVStack": "LazyVStack { /* content */ }",
    "LazyHStack": "LazyHStack { /* content */ }",
    "Grid": "Grid { GridRow { /* cells */ } }",
    "Spacer": "Spacer()",
    "Divider": "Divider()",
    
    # Containers
    "List": "List { /* items */ }",
    "Form": "Form { /* sections */ }",
    "Section": "Section(\"Header\") { /* content */ }",
    "ScrollView": "ScrollView { /* content */ }",
    "LazyVGrid": "LazyVGrid(columns: columns) { /* items */ }",
    "LazyHGrid": "LazyHGrid(rows: rows) { /* items */ }",
    
    # Navigation
    "NavigationStack": "NavigationStack { /* content */ }",
    "NavigationLink": "NavigationLink(\"Title\") { DetailView() }",
    "TabView": "TabView { /* tabs */ }",
    "Sheet": ".sheet(isPresented: $isShowing) { /* content */ }",
    "Alert": ".alert(\"Title\", isPresented: $showAlert) { /* buttons */ }",
    
    # Shapes
    "Rectangle": "Rectangle()",
    "RoundedRectangle": "RoundedRectangle(cornerRadius: 10)",
    "Circle": "Circle()",
    "Ellipse": "Ellipse()",
    "Capsule": "Capsule()",
    "Path": "Path { path in /* draw */ }",
}

SWIFTUI_MODIFIERS = {
    # Layout
    ".frame": ".frame(width: 100, height: 100)",
    ".padding": ".padding()",
    ".offset": ".offset(x: 10, y: 10)",
    ".position": ".position(x: 100, y: 100)",
    
    # Appearance
    ".foregroundColor": ".foregroundStyle(.blue)",
    ".background": ".background(.gray)",
    ".opacity": ".opacity(0.5)",
    ".cornerRadius": ".clipShape(RoundedRectangle(cornerRadius: 10))",
    ".shadow": ".shadow(radius: 5)",
    ".blur": ".blur(radius: 3)",
    
    # Text
    ".font": ".font(.title)",
    ".fontWeight": ".fontWeight(.bold)",
    ".lineLimit": ".lineLimit(2)",
    ".multilineTextAlignment": ".multilineTextAlignment(.center)",
    
    # Interaction
    ".onTapGesture": ".onTapGesture { /* action */ }",
    ".onLongPressGesture": ".onLongPressGesture { /* action */ }",
    ".gesture": ".gesture(DragGesture())",
    ".disabled": ".disabled(true)",
    
    # Animation
    ".animation": ".animation(.easeInOut, value: value)",
    ".transition": ".transition(.slide)",
    ".withAnimation": "withAnimation { /* changes */ }",
    
    # Lifecycle
    ".onAppear": ".onAppear { /* action */ }",
    ".onDisappear": ".onDisappear { /* action */ }",
    ".task": ".task { await /* async */ }",
    ".onChange": ".onChange(of: value) { /* action */ }",
}

# =============================================================================
# XCODE PROJECT SETTINGS
# =============================================================================

XCODE_BUILD_SETTINGS = {
    # Deployment
    "IPHONEOS_DEPLOYMENT_TARGET": "17.0",
    "MACOSX_DEPLOYMENT_TARGET": "14.0",
    "TVOS_DEPLOYMENT_TARGET": "17.0",
    "WATCHOS_DEPLOYMENT_TARGET": "10.0",
    
    # Swift
    "SWIFT_VERSION": "5.0",
    "SWIFT_OPTIMIZATION_LEVEL": "-O",
    
    # Code Signing
    "CODE_SIGN_STYLE": "Automatic",
    "CODE_SIGN_IDENTITY": "Apple Development",
    "DEVELOPMENT_TEAM": "",
    
    # Product
    "PRODUCT_NAME": "$(TARGET_NAME)",
    "PRODUCT_BUNDLE_IDENTIFIER": "",
    
    # Build
    "ENABLE_BITCODE": "NO",
    "DEBUG_INFORMATION_FORMAT": "dwarf-with-dsym",
    "GCC_OPTIMIZATION_LEVEL": "0",  # Debug
}

# =============================================================================
# COMMON PATTERNS
# =============================================================================

CODE_PATTERNS = {
    # Singleton
    "singleton": """
class Singleton {
    static let shared = Singleton()
    private init() {}
}
""",
    
    # Observable ViewModel
    "viewmodel": """
@Observable
final class ViewModel {
    var items: [Item] = []
    var isLoading = false
    var error: Error?
    
    func load() async {
        isLoading = true
        defer { isLoading = false }
        
        do {
            items = try await service.fetchItems()
        } catch {
            self.error = error
        }
    }
}
""",
    
    # Network Service
    "network_service": """
actor NetworkService {
    static let shared = NetworkService()
    
    private let session: URLSession
    private let decoder = JSONDecoder()
    
    init(session: URLSession = .shared) {
        self.session = session
        decoder.keyDecodingStrategy = .convertFromSnakeCase
    }
    
    func fetch<T: Decodable>(_ type: T.Type, from url: URL) async throws -> T {
        let (data, response) = try await session.data(from: url)
        
        guard let httpResponse = response as? HTTPURLResponse,
              (200...299).contains(httpResponse.statusCode) else {
            throw URLError(.badServerResponse)
        }
        
        return try decoder.decode(T.self, from: data)
    }
}
""",
    
    # SwiftData Model
    "swiftdata_model": """
import SwiftData

@Model
final class Item {
    var name: String
    var timestamp: Date
    var isCompleted: Bool
    
    init(name: String, timestamp: Date = .now, isCompleted: Bool = false) {
        self.name = name
        self.timestamp = timestamp
        self.isCompleted = isCompleted
    }
}
""",
    
    # Codable Model
    "codable_model": """
struct User: Codable, Identifiable {
    let id: UUID
    var name: String
    var email: String
    var createdAt: Date
    
    enum CodingKeys: String, CodingKey {
        case id
        case name
        case email
        case createdAt = "created_at"
    }
}
""",
    
    # SwiftUI List View
    "list_view": """
struct ItemListView: View {
    @State private var items: [Item] = []
    @State private var isLoading = false
    
    var body: some View {
        NavigationStack {
            List(items) { item in
                NavigationLink(value: item) {
                    ItemRow(item: item)
                }
            }
            .navigationTitle("Items")
            .navigationDestination(for: Item.self) { item in
                ItemDetailView(item: item)
            }
            .overlay {
                if isLoading {
                    ProgressView()
                }
            }
            .task {
                await loadItems()
            }
        }
    }
    
    private func loadItems() async {
        isLoading = true
        defer { isLoading = false }
        // Load items
    }
}
""",
}

# =============================================================================
# ERROR FIXES
# =============================================================================

COMMON_BUILD_ERRORS = {
    "cannot find type": {
        "cause": "Missing import or undefined type",
        "fix": "Add appropriate import or define the type",
    },
    "value of type has no member": {
        "cause": "Incorrect method/property name or wrong type",
        "fix": "Check API documentation for correct member name",
    },
    "cannot convert value of type": {
        "cause": "Type mismatch",
        "fix": "Use proper type conversion or change variable type",
    },
    "missing argument label": {
        "cause": "Function call missing required argument label",
        "fix": "Add the required argument label",
    },
    "cannot use mutating member": {
        "cause": "Trying to mutate immutable value",
        "fix": "Change let to var or use mutating method",
    },
    "actor-isolated property": {
        "cause": "Accessing actor property without await",
        "fix": "Add await or use nonisolated if safe",
    },
    "reference to captured var": {
        "cause": "Capturing mutable variable in escaping closure",
        "fix": "Use capture list [variable] or convert to class",
    },
}
