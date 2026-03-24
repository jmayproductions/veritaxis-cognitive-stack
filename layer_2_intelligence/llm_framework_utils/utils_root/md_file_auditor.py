#!/usr/bin/env python3
"""
MD File Audit System
===================

Systematically audits all MD files to find systems, capabilities, and configurations
that should be integrated into the ultimate enhanced trainer.
"""

import os
from pathlib import Path
import re
from typing import Dict, List, Set, Optional

class MDFileAuditor:
    """Comprehensive MD file auditor for system discovery"""
    
    def __init__(self):
        self.discovered_systems = {}
        self.capability_keywords = [
            'system', 'engine', 'trainer', 'pipeline', 'processor',
            'analyzer', 'classifier', 'generator', 'builder', 'manager',
            'optimizer', 'enhancer', 'controller', 'scheduler', 'validator',
            'integrator', 'compositor', 'renderer', 'simulator'
        ]
        self.file_patterns = [
            r'\.py\b', r'\.json\b', r'\.md\b', r'\.yaml\b', r'\.yml\b'
        ]
        
    def find_project_md_files(self) -> List[str]:
        """Find all MD files in project (excluding utils)"""
        md_files = []
        for root, dirs, files in os.walk('.'):
            # Skip utility directories
            if 'utils' in root or '.git' in root or '__pycache__' in root:
                continue
            
            for file in files:
                if file.endswith('.md'):
                    md_files.append(os.path.join(root, file))
        
        return sorted(md_files)
    
    def extract_python_files_mentioned(self, content: str) -> Set[str]:
        """Extract Python files mentioned in MD content"""
        python_files = set()
        patterns = [
            r'`([a-zA-Z_][a-zA-Z0-9_]*\.py)`',
            r'"([a-zA-Z_][a-zA-Z0-9_]*\.py)"',
            r'([a-zA-Z_][a-zA-Z0-9_]*\.py)\b',
            r'python ([a-zA-Z_][a-zA-Z0-9_]*\.py)',
            r'from ([a-zA-Z_][a-zA-Z0-9_]*) import',
            r'import ([a-zA-Z_][a-zA-Z0-9_]*)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                if '.py' in match:
                    python_files.add(match)
                else:
                    python_files.add(f"{match}.py")
        
        return python_files
    
    def extract_json_files_mentioned(self, content: str) -> Set[str]:
        """Extract JSON files mentioned in MD content"""
        json_files = set()
        patterns = [
            r'`([a-zA-Z_][a-zA-Z0-9_\-\(\)]*\.json)`',
            r'"([a-zA-Z_][a-zA-Z0-9_\-\(\)]*\.json)"',
            r'([a-zA-Z_][a-zA-Z0-9_\-\(\)]*\.json)\b'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                json_files.add(match)
        
        return json_files
    
    def extract_capabilities_mentioned(self, content: str) -> Set[str]:
        """Extract capability/system keywords mentioned"""
        capabilities = set()
        
        # Look for system names with keywords
        for keyword in self.capability_keywords:
            pattern = fr'([A-Z][a-zA-Z]*{keyword.title()})'
            matches = re.findall(pattern, content)
            capabilities.update(matches)
            
            pattern = fr'([a-z_]+{keyword})'
            matches = re.findall(pattern, content)
            capabilities.update(matches)
        
        # Look for numbered/listed capabilities
        patterns = [
            r'^\s*-\s*\*\*([^*]+)\*\*',  # **Bold items**
            r'^\s*\d+\.\s*\*\*([^*]+)\*\*',  # 1. **Numbered items**
            r'^\s*•\s*([^:]+):',  # • Bullet items:
            r'^\s*-\s*([^:]+):',  # - List items:
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content, re.MULTILINE)
            capabilities.update(matches)
        
        return capabilities
    
    def audit_md_file(self, filepath: str) -> Dict:
        """Audit a single MD file for systems and capabilities"""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            result = {
                'filepath': filepath,
                'size': len(content),
                'python_files': self.extract_python_files_mentioned(content),
                'json_files': self.extract_json_files_mentioned(content),
                'capabilities': self.extract_capabilities_mentioned(content),
                'lines': len(content.split('\n')),
                'contains_system_info': any(keyword in content.lower() for keyword in self.capability_keywords)
            }
            
            return result
            
        except Exception as e:
            return {
                'filepath': filepath,
                'error': str(e),
                'size': 0,
                'python_files': set(),
                'json_files': set(),
                'capabilities': set(),
                'lines': 0,
                'contains_system_info': False
            }
    
    def audit_all_md_files(self) -> Dict:
        """Audit all MD files in the project"""
        print("🔍 MD File Audit - Discovering Systems and Capabilities")
        print("=" * 60)
        
        md_files = self.find_project_md_files()
        print(f"📄 Found {len(md_files)} MD files to audit")
        
        all_results = {}
        total_python_files = set()
        total_json_files = set()
        total_capabilities = set()
        
        for md_file in md_files:
            print(f"📋 Auditing: {md_file}")
            result = self.audit_md_file(md_file)
            all_results[md_file] = result
            
            if 'error' not in result:
                total_python_files.update(result['python_files'])
                total_json_files.update(result['json_files'])
                total_capabilities.update(result['capabilities'])
                
                # Show summary for files with significant content
                if result['contains_system_info'] and result['lines'] > 50:
                    print(f"  ✅ {result['lines']} lines, {len(result['python_files'])} .py files, {len(result['json_files'])} .json files")
            else:
                print(f"  ❌ Error: {result['error']}")
        
        print(f"\n📊 AUDIT SUMMARY:")
        print(f"  📁 MD files audited: {len(md_files)}")
        print(f"  🐍 Python files mentioned: {len(total_python_files)}")
        print(f"  📄 JSON files mentioned: {len(total_json_files)}")
        print(f"  ⚡ Capabilities discovered: {len(total_capabilities)}")
        
        print(f"\n🐍 PYTHON FILES MENTIONED:")
        for py_file in sorted(total_python_files):
            exists = "✅" if os.path.exists(py_file) else "❌"
            print(f"  {exists} {py_file}")
        
        print(f"\n📄 JSON FILES MENTIONED:")
        for json_file in sorted(total_json_files):
            exists = "✅" if os.path.exists(json_file) else "❌"
            print(f"  {exists} {json_file}")
        
        print(f"\n⚡ DISCOVERED CAPABILITIES:")
        for capability in sorted(total_capabilities)[:20]:  # Show first 20
            print(f"  • {capability}")
        if len(total_capabilities) > 20:
            print(f"  • ... and {len(total_capabilities) - 20} more")
        
        return {
            'total_files': len(md_files),
            'results': all_results,
            'summary': {
                'total_python_files': total_python_files,
                'total_json_files': total_json_files,
                'total_capabilities': total_capabilities
            }
        }

def main():
    """Main audit function"""
    auditor = MDFileAuditor()
    results = auditor.audit_all_md_files()
    
    # Save results
    import json
    with open('md_audit_results.json', 'w', encoding='utf-8') as f:
        # Convert sets to lists for JSON serialization
        results_serializable = results.copy()
        results_serializable['summary']['total_python_files'] = sorted(list(results['summary']['total_python_files']))
        results_serializable['summary']['total_json_files'] = sorted(list(results['summary']['total_json_files']))
        results_serializable['summary']['total_capabilities'] = sorted(list(results['summary']['total_capabilities']))
        
        # Convert sets in individual results
        for filepath, result in results_serializable['results'].items():
            if 'python_files' in result:
                result['python_files'] = sorted(list(result['python_files']))
                result['json_files'] = sorted(list(result['json_files']))
                result['capabilities'] = sorted(list(result['capabilities']))
        
        json.dump(results_serializable, f, indent=2, ensure_ascii=False)
    
    print(f"\n💾 Results saved to: md_audit_results.json")
    return results

if __name__ == "__main__":
    main()