import sys
from core.logic_registry import load_logic_module

def run_cli():
    print("🔍 Veritaxis CLI Shell")
    print("Type a logic key (e.g., ESA-100+, NPRS) or 'exit'.")

    while True:
        cmd = input("> ").strip()
        if cmd.lower() in ("exit", "quit"):
            break
        try:
            content = load_logic_module(cmd)
            print(f"\n📄 {cmd} Module Loaded\n" + "-"*50)
            print(content[:1000] + "\n...")  # Preview first 1000 chars
        except Exception as e:
            print(f"[!] Error: {e}")

if __name__ == "__main__":
    run_cli()
