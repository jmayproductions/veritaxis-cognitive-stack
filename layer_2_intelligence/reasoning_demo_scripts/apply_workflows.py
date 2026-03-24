#!/usr/bin/env python3
"""
Apply GitHub Actions workflows to all frameworks
This script copies the workflow files to each framework directory
"""

import os
import shutil
from pathlib import Path

FRAMEWORKS_ROOT = Path("s:/Stack Template/frameworks")
WORKFLOW_SOURCE = FRAMEWORKS_ROOT / "assumption_to_system_translator" / ".github" / "workflows"

# List of all frameworks
FRAMEWORKS = [
    "assumption_to_system_translator",
    "conflict_resolution",
    "decision_operating_system",
    "DOE",
    "failsafe_system",
    "failure-first architecture pack",
    "graceful_degradation_engine",
    "if_this_then_that_plus_plus_engine",
    "llm_framework",
    "llm_logic",
    "marketplace_licensing",
    "retrieval_augmented_generation_system",
    "thinking_module",
    "ULSG",
    "universal_ingestor",
    "universal_system_scafffold",
    "upas",
]

def apply_workflows():
    """Copy workflows to all frameworks"""
    if not WORKFLOW_SOURCE.exists():
        print(f"ERROR: Workflow source not found: {WORKFLOW_SOURCE}")
        return False
    
    success_count = 0
    fail_count = 0
    
    for framework in FRAMEWORKS:
        framework_path = FRAMEWORKS_ROOT / framework
        
        if not framework_path.exists():
            print(f"SKIP: {framework} - directory not found")
            continue
        
        # Create .github/workflows directory
        workflows_dir = framework_path / ".github" / "workflows"
        workflows_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy workflow files
        for workflow_file in ["test.yml", "release.yml"]:
            src = WORKFLOW_SOURCE / workflow_file
            dst = workflows_dir / workflow_file
            
            if src.exists():
                try:
                    shutil.copy2(src, dst)
                    print(f"✓ {framework}: {workflow_file}")
                    success_count += 1
                except Exception as e:
                    print(f"✗ {framework}: {workflow_file} - {e}")
                    fail_count += 1
            else:
                print(f"? {framework}: {workflow_file} - source not found")
    
    print(f"\nSummary: {success_count} successes, {fail_count} failures")
    return fail_count == 0

if __name__ == "__main__":
    apply_workflows()
