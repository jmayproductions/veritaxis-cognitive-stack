"""
Simple circular dependency checker for S_TIER_LLM_CORE
Does not require graphviz/dot.
"""
import os
import re
import sys
from pathlib import Path
from collections import defaultdict
from typing import Set, Dict, List

def find_imports(file_path: Path, package_root: Path) -> Set[str]:
    """Extract all local imports from a Python file."""
    imports = set()
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except:
        return imports
    
    # Remove docstrings to avoid false positives from examples
    # Remove triple-quoted strings
    content = re.sub(r'""".*?"""', '', content, flags=re.DOTALL)
    content = re.sub(r"'''.*?'''", '', content, flags=re.DOTALL)
    
    # Match: from S_TIER_LLM_CORE.xxx import ...
    # Match: from .xxx import ...
    # Match: from ..xxx import ...
    for match in re.finditer(r'^from\s+(S_TIER_LLM_CORE\.[\w.]+|\.[\w.]*)\s+import', content, re.MULTILINE):
        imp = match.group(1)
        
        # Convert relative to absolute
        if imp.startswith('.'):
            # Get module path relative to package root
            rel_path = file_path.relative_to(package_root).parent
            module_parts = list(rel_path.parts)
            
            # Count leading dots
            dots = len(imp) - len(imp.lstrip('.'))
            rest = imp.lstrip('.')
            
            # Go up 'dots-1' levels
            if dots > 1:
                module_parts = module_parts[:-(dots-1)]
            
            # Add the import path
            if rest:
                module_parts.extend(rest.split('.'))
            
            imp = 'S_TIER_LLM_CORE.' + '.'.join(module_parts)
        
        imports.add(imp)
    
    return imports

def build_dependency_graph(root_path: Path) -> Dict[str, Set[str]]:
    """Build module dependency graph."""
    graph = defaultdict(set)
    
    for py_file in root_path.rglob('*.py'):
        if '__pycache__' in str(py_file):
            continue
        
        # Get module name
        rel_path = py_file.relative_to(root_path)
        if rel_path.name == '__init__.py':
            module = 'S_TIER_LLM_CORE.' + '.'.join(rel_path.parent.parts) if rel_path.parent.parts else 'S_TIER_LLM_CORE'
        else:
            module_parts = list(rel_path.parent.parts) + [rel_path.stem]
            module = 'S_TIER_LLM_CORE.' + '.'.join(module_parts) if module_parts != ['.'] else 'S_TIER_LLM_CORE'
        
        # Get imports
        imports = find_imports(py_file, root_path)
        
        # Add to graph (only S_TIER_LLM_CORE imports)
        for imp in imports:
            if imp.startswith('S_TIER_LLM_CORE.'):
                graph[module].add(imp)
    
    return graph

def find_cycles_dfs(graph: Dict[str, Set[str]]) -> List[List[str]]:
    """Find all cycles using DFS. Ignore parent->child package imports."""
    cycles = []
    visited = set()
    rec_stack = set()
    path = []
    
    def is_parent_child_import(parent: str, child: str) -> bool:
        """Check if child is direct submodule of parent (e.g., pkg -> pkg.submod)."""
        return child.startswith(parent + '.')
    
    def dfs(node: str):
        if node in rec_stack:
            # Found cycle
            idx = path.index(node)
            cycle = path[idx:] + [node]
            
            # Filter out parent->child package imports
            is_real_cycle = False
            for i in range(len(cycle) - 1):
                if not is_parent_child_import(cycle[i], cycle[i+1]):
                    is_real_cycle = True
                    break
            
            if is_real_cycle and cycle not in cycles and list(reversed(cycle)) not in cycles:
                cycles.append(cycle)
            return
        
        if node in visited:
            return
        
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        for neighbor in graph.get(node, []):
            # Skip parent->child imports (package __init__ importing submodules)
            if not is_parent_child_import(node, neighbor):
                dfs(neighbor)
        
        path.pop()
        rec_stack.remove(node)
    
    for node in graph:
        dfs(node)
    
    return cycles

def main():
    root = Path(r'S:\Stack Template\frameworks\S_TIER_LLM_CORE')
    
    print("Building dependency graph...")
    graph = build_dependency_graph(root)
    
    print(f"Found {len(graph)} modules with dependencies")
    
    print("\nChecking for circular dependencies...")
    cycles = find_cycles_dfs(graph)
    
    if cycles:
        print(f"\nFound {len(cycles)} circular dependency cycles:\n")
        for i, cycle in enumerate(cycles, 1):
            print(f"Cycle {i}:")
            for j, module in enumerate(cycle[:-1]):
                print(f"  {module}")
                print(f"    imports")
            print(f"  {cycle[-1]}\n")
    else:
        print("\nOK: No circular dependencies found!")
    
    return len(cycles)

if __name__ == '__main__':
    sys.exit(main())
