"""
Fix CoreError → CoreException across codebase
"""

import re
from pathlib import Path

def fix_file(filepath: Path):
    """Fix CoreError references in a file."""
    content = filepath.read_text(encoding='utf-8')
    original = content
    
    # Fix import statements
    content = re.sub(
        r'from\s+(\.+core\w*)\s+import\s+([^)]+,\s*)?CoreError([,\s])',
        r'from \1 import \2CoreException\3',
        content
    )
    
    # Fix usages (Err(CoreError(...)) → Err(CoreException(...)))
    content = content.replace('Err(CoreError(', 'Err(CoreException(')
    content = content.replace('raise CoreError(', 'raise CoreException(')
    content = content.replace('error=CoreError(', 'error=CoreException(')
    content = content.replace('or CoreError(', 'or CoreException(')
    
    if content != original:
        filepath.write_text(content, encoding='utf-8')
        print(f"✅ Fixed: {filepath}")
        return True
    return False

def main():
    """Fix all Python files."""
    root = Path("S:/Stack Template/frameworks/S_TIER_LLM_CORE")
    fixed = 0
    
    for pyfile in root.rglob("*.py"):
        if fix_file(pyfile):
            fixed += 1
    
    print(f"\n✅ Fixed {fixed} files")

if __name__ == "__main__":
    main()
