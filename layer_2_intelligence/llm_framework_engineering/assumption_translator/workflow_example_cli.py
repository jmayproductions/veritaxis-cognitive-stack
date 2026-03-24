#!/usr/bin/env python3
"""
AST CLI Workflow Example

Demonstrates the complete AST pipeline using the CLI interface (PROMPT 7).
Shows how to go from messy idea → validated system contract using ast commands.
"""

import os
import subprocess
import sys
from pathlib import Path

# Set API key
API_KEY = os.environ.get("ANTHROPIC_API_KEY")
if not API_KEY:
    print("❌ ANTHROPIC_API_KEY not set")
    sys.exit(1)

PROJECT_DIR = "./example_auth_system"

def run_command(cmd: str, description: str):
    """Run a CLI command and print results"""
    print("\n" + "="*60)
    print(f"📍 {description}")
    print("="*60)
    print(f"$ {cmd}\n")
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.stdout:
        print(result.stdout)
    
    if result.returncode != 0:
        print(f"❌ Command failed with exit code {result.returncode}")
        if result.stderr:
            print(result.stderr)
        sys.exit(result.returncode)
    
    return result


def main():
    """Run complete AST workflow via CLI"""
    
    print("""
╔════════════════════════════════════════════════════════════╗
║                                                            ║
║  AST CLI WORKFLOW EXAMPLE                                  ║
║  Assumption-to-System Translator                           ║
║                                                            ║
║  This example demonstrates PROMPT 7:                       ║
║  - Initialize project                                      ║
║  - Run full pipeline                                       ║
║  - Validate contract                                       ║
║  - Export deliverables                                     ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # Create idea file
    idea_path = Path("auth_idea.txt")
    idea_content = """
Build a secure user authentication system with:

- Email/password login
- Multi-factor authentication (SMS, TOTP)
- Biometric fallback (Face ID, Touch ID)
- Session management
- Password reset flow
- Account lockout after failed attempts
- Audit logging for compliance

Assumptions:
- Users will adopt MFA quickly
- SMS delivery is reliable
- Biometrics are more secure than passwords
- We can handle 100K concurrent users
- Password resets complete in < 5 minutes

Constraints:
- Must comply with GDPR, SOC2
- 99.9% uptime SLA
- Response time < 200ms
- Support 10 languages
    """
    
    idea_path.write_text(idea_content.strip())
    print(f"✅ Created idea file: {idea_path}")
    
    # ==================================================================
    # STEP 1: Initialize Project
    # ==================================================================
    run_command(
        f"ast init {PROJECT_DIR} --api-key {API_KEY}",
        "STEP 1: Initialize AST project structure"
    )
    
    # ==================================================================
    # STEP 2: Run Full Pipeline (Batch Mode)
    # ==================================================================
    run_command(
        f"""ast run {PROJECT_DIR} \
--idea {idea_path} \
--system-name "User Authentication System" \
--version "1.0.0" \
--purpose "Secure multi-factor authentication with biometric fallback" \
--owner "Security Team" \
--mode batch""",
        "STEP 2: Run full AST pipeline (PROMPT 1-6)"
    )
    
    # ==================================================================
    # STEP 3: Check Status
    # ==================================================================
    run_command(
        f"ast status {PROJECT_DIR}",
        "STEP 3: Check workflow status"
    )
    
    # ==================================================================
    # STEP 4: Validate Contract
    # ==================================================================
    run_command(
        f"ast validate {PROJECT_DIR} --stage contract",
        "STEP 4: Validate system contract"
    )
    
    # ==================================================================
    # STEP 5: Export All Formats
    # ==================================================================
    export_dir = Path("./deliverables")
    run_command(
        f"ast export {PROJECT_DIR} --format all --output {export_dir}",
        "STEP 5: Export contract to all formats"
    )
    
    # ==================================================================
    # Summary
    # ==================================================================
    print("\n" + "="*60)
    print("✅ AST WORKFLOW COMPLETE!")
    print("="*60)
    
    print(f"\n📁 Project directory: {PROJECT_DIR}")
    print(f"   - Assumptions: {PROJECT_DIR}/assumptions/assumption_ledger.json")
    print(f"   - Logic: {PROJECT_DIR}/logic/logic_ledger.json")
    print(f"   - Failures: {PROJECT_DIR}/failures/failure_ledger.json")
    print(f"   - Degradation: {PROJECT_DIR}/degraded_modes/degradation_ledger.json")
    print(f"   - Telemetry: {PROJECT_DIR}/telemetry/telemetry_ledger.json")
    print(f"   - Contract: {PROJECT_DIR}/contracts/contract_ledger.json")
    
    print(f"\n📦 Deliverables exported to: {export_dir}/")
    print(f"   - contract.json (machine-readable)")
    print(f"   - contract_spec.md (human-readable)")
    print(f"   - contract_schema.json (strict JSON Schema)")
    print(f"   - package_spec.md (drop-in documentation)")
    
    print("\n🎯 Next steps:")
    print("   1. Review contract_spec.md for system overview")
    print("   2. Use contract_schema.json for CI/CD validation")
    print("   3. Share package_spec.md with stakeholders")
    print("   4. Implement system according to contract")
    
    print("\n🔄 To re-run with refinements:")
    print(f"   ast reset {PROJECT_DIR} --confirm")
    print(f"   ast extract-assumptions {PROJECT_DIR} --idea idea.txt --feedback \"Add OAuth assumptions\"")
    print(f"   ast run {PROJECT_DIR} --idea idea.txt ...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Workflow interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Workflow failed: {e}")
        sys.exit(1)
