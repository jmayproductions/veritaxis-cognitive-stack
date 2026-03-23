"""Phase 27 git add + commit + push via subprocess (bypasses posh-git prompt pollution)."""
import subprocess, os

REPO = r'S:\Stack Template\module_bench\thinking_module\thinking_types'
GIT = r'C:\Program Files\Git\bin\git.exe'
RESULT = os.path.join(REPO, 'phase27_push_result.txt')
env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0'}

lines = []

def run(args, **kw):
    r = subprocess.run([GIT] + args, cwd=REPO, capture_output=True, text=True, env=env, **kw)
    out = (r.stdout + r.stderr).strip()
    lines.append(f"CMD: git {' '.join(args)}")
    lines.append(f"RC:  {r.returncode}")
    lines.append(out[:2000] if out else "(no output)")
    lines.append("")
    return r.returncode

# Step 1: Stage all
rc = run(['add', '-A'])
lines.append(f"STAGE RC={rc}")

# Step 2: Commit
msg = "feat: Phase 27 cross-integration - 43 new modules (157 total)\n\nSources mined:\n- S:\\dev\\Veritaxis\\core\\ (veritaxis_core_engine, credibility_engine, event_intelligence,\n  graph_intelligence, narrative_discovery, osint_sensor_grid, delivery_engine, doe_system)\n- S:\\dev\\Veritaxis\\agents\\ (agent_spec_library with 58 specs)\n- S:\\MaySkull\\mayskull\\layer_1_engines\\ (assumption_translator, conflict_resolution_os,\n  graceful_degradation_engine, itt_engine, rag_system_engine)\n- S:\\MaySkull\\mayskull\\layer_3_agents\\ (21 agent system modules: reasoning_agents,\n  swarm_intelligence_agents, simulation_agents, power_control_agents, psychology_agents,\n  agent_evolution_system, agent_memory_system, agent_autonomy_system, agent_identity_system,\n  agent_governance_system, agent_meta_system, agent_scoring_system, agent_validation_system,\n  agent_security_system, agent_scaling_system, agent_intake_system, agent_execution_system,\n  agent_reality_system, agent_system_health, agent_monetization_system, agent_thinking_system)\n- S:\\MaySkull\\codebase\\ remaining (neural_pixelization, audio_intelligence, animation_engine,\n  game_engine_core, reinforcement_learning_advanced, veritaxis_tools, isometric_engine, pcgml_system)\n- cross_integration_hub (routes all 157 modules via 8 domain chains)\n\nRegistry: 114 \u2192 157 modules | Version: 2.0.0 \u2192 2.1.0\nDocs updated: BOOT.md, README.md, CLAUDE.md, STACK_INDEX.md, MINING_ROADMAP.md"
rc = run(['commit', '-m', msg])
lines.append(f"COMMIT RC={rc}")

# Step 3: Push
rc = run(['push', 'origin', 'master'])
lines.append(f"PUSH RC={rc}")

with open(RESULT, 'w', encoding='utf-8') as f:
    f.write('\n'.join(lines))
print('\n'.join(lines))
