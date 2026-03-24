"""
Entry point for running AST CLI as a module

Usage:
    python -m assumption_to_system_translator <command> [args]

Examples:
    python -m assumption_to_system_translator init ./project --api-key $KEY
    python -m assumption_to_system_translator run ./project --idea idea.txt ...
    python -m assumption_to_system_translator status ./project
"""

from .workflow_cli import main

if __name__ == "__main__":
    main()
