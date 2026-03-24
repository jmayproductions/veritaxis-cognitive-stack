"""
Example 1: Basic Documentation Generation

Demonstrates:
- Analyzing Python classes
- Generating documentation sections
- Exporting to markdown
"""

from dataclasses import dataclass
from typing import Optional
from living_docs import (
    LivingDocs,
    DocsConfig,
    SchemaAnalyzer,
)


# Example domain models to document
@dataclass
class User:
    """User account in the system"""
    id: str
    username: str
    email: str
    is_active: bool = True
    role: Optional[str] = None


@dataclass
class Product:
    """Product in the catalog"""
    id: str
    name: str
    price: float
    stock_quantity: int
    category: str
    
    def is_available(self) -> bool:
        """Check if product is in stock"""
        return self.stock_quantity > 0


def main():
    print("=" * 60)
    print("Living Docs - Example 1: Basic Documentation")
    print("=" * 60)
    
    # Step 1: Analyze schemas
    print("\n1. Analyzing schemas...")
    analyzer = SchemaAnalyzer()
    
    user_info = analyzer.analyze_python_class(User)
    print(f"   - Analyzed User class: {len(user_info.fields)} fields")
    
    product_info = analyzer.analyze_python_class(Product)
    print(f"   - Analyzed Product class: {len(product_info.fields)} fields, {len(product_info.methods)} methods")
    
    # Step 2: Extract insights
    print("\n2. Extracting documentation insights...")
    
    assumptions = analyzer.extract_assumptions(user_info)
    print(f"   - User assumptions: {len(assumptions)}")
    for assumption in assumptions[:2]:
        print(f"     • {assumption}")
    
    validations = analyzer.extract_validation_rules(product_info)
    print(f"   - Product validation rules: {len(validations)}")
    for rule in validations[:2]:
        print(f"     • {rule['name']}: {rule['description']}")
    
    extensions = analyzer.extract_extension_points(product_info)
    print(f"   - Product extension points: {len(extensions)}")
    for ext in extensions[:2]:
        print(f"     • {ext['name']}")
    
    # Step 3: Generate documentation
    print("\n3. Generating documentation...")
    
    config = DocsConfig(
        component_name="UserProductService",
        version="1.0.0",
        output_dir="docs_output",
        formats={"markdown"},
    )
    
    docs = LivingDocs(config)
    
    # Manually add schema info (in real use, would scan source files)
    from living_docs.schema_analyzer import SchemaInfo
    schema_info = SchemaInfo(types=[user_info, product_info])
    
    # Generate sections
    sections = docs.doc_generator.generate(
        component_name="UserProductService",
        version="1.0.0",
        sources={"schemas": schema_info},
    )
    
    print(f"   - Generated {len(sections)} documentation sections")
    for section in sections:
        print(f"     • {section.title}")
    
    # Step 4: Export to markdown
    print("\n4. Exporting to markdown...")
    
    docs.sections = sections
    output_path = docs.export_markdown()
    
    print(f"   ✓ Exported to: {output_path}")
    
    # Step 5: Display sample content
    print("\n5. Sample documentation content:")
    print("-" * 60)
    
    for section in sections[:2]:  # Show first 2 sections
        print(f"\n## {section.title}\n")
        content_preview = section.content[:200] + "..." if len(section.content) > 200 else section.content
        print(content_preview)
        print()
    
    print("=" * 60)
    print("✓ Documentation generation complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
