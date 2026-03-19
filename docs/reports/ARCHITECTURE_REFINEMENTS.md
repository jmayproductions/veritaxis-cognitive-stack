# Routing Architecture Refinements + Gap Deep-Dives
**Date:** March 17, 2026 | **Status:** PRE-IMPLEMENTATION REVIEW | **Owner:** Integration Team

---

## PART 1: COMPREHENSIVE ARCHITECTURE REFINEMENTS

### 1. Capability Scoring Function (Enhanced)

**Current Formula (Simplified):**
```
relevance = 0.4 * cap_score + 0.3 * domain_score + 0.2 * perf_score + 0.1 * layer_score
```

**Problems:**
- Flat weighting doesn't distinguish between high-confidence vs low-confidence matches
- No penalty for agents with conflicting dependencies
- Doesn't account for agent specialization (expert vs generalist)
- Missing: recency bias (newer agents untested), failure history

**Refined Formula (v2.0):**

```python
def score_agent_v2(agent_spec, query_context, agent_history=None):
    """
    Enhanced relevance scoring with 8 components.
    
    Components:
    1. Capability Match (40%) — Required caps met, optional bonus
    2. Domain Specialization (25%) — Category alignment + expertise depth
    3. Performance Tier (15%) — Response latency + resource efficiency
    4. Layer Position (10%) — Earlier layers (reasoning) weighted higher
    5. Confidence Factor (5%) — Historical success rate on similar problems
    6. Dependency Health (3%) — Are dependencies available + healthy?
    7. Expertise Depth (1%) — Narrowly specialized > broadly generalist
    8. Recency Adjustment (-1%) — Small penalty for untested new agents
    
    Total: 100%
    
    Scoring Tiers:
    - Tier 1 (Primary): relevance ≥ 0.85
    - Tier 2 (Secondary): 0.70 ≤ relevance < 0.85
    - Tier 3 (Fallback): 0.50 ≤ relevance < 0.70
    - Tier 4 (Last Resort): relevance < 0.50
    
    Min threshold: 0.50 (agents below this filtered out)
    """
    
    # 1. Capability Match (40%)
    required_met = sum(1 for c in query["required_caps"] 
                      if c in agent_spec.capability_tags)
    optional_met = sum(1 for c in query["optional_caps"] 
                      if c in agent_spec.capability_tags)
    
    if required_met == 0 and query["required_caps"]:
        return None  # Hard filter: no required caps
    
    cap_score = (
        min(required_met / max(len(query["required_caps"]), 1), 1.0) * 0.75 +
        min(optional_met / max(len(query["optional_caps"]), 1), 1.0) * 0.25
    )
    cap_component = 0.40 * cap_score
    
    # 2. Domain Specialization (25%)
    domain_match = agent_spec.category == query["domain"]
    domain_score = 1.0 if domain_match else 0.3  # Boost for domain match
    
    # Depth penalty: generalist agents score lower if specialist available
    if agent_spec.is_generalist and query.get("prefer_specialist"):
        domain_score *= 0.7
    
    domain_component = 0.25 * domain_score
    
    # 3. Performance Tier (15%)
    tier_score = {
        "tier_1": 1.0,    # <50ms response
        "tier_2": 0.8,    # 50-100ms
        "tier_3": 0.6,    # 100-200ms
        "tier_4": 0.4,    # >200ms (slow agents penalized)
        "unknown": 0.5,
    }.get(agent_spec.performance_tier, 0.5)
    perf_component = 0.15 * tier_score
    
    # 4. Layer Position (10%)
    # Earlier layers (L0-L3 reasoning) get boost; later layers (L5-L7) penalized
    layer_boost = max(0, 1.0 - (agent_spec.layer / 10.0))
    layer_component = 0.10 * layer_boost
    
    # 5. Confidence Factor (5%) — Historical success rate
    if agent_history:
        total_invocations = agent_history.get("total_calls", 1)
        successful_invocations = agent_history.get("successful_calls", 0)
        confidence = successful_invocations / max(total_invocations, 1)
    else:
        confidence = 0.5  # Default for new agents
    confidence_component = 0.05 * confidence
    
    # 6. Dependency Health (3%)
    broken_deps = sum(1 for dep in agent_spec.dependencies 
                     if dep not in registry.agents)
    if broken_deps > 0:
        dep_health = max(0, 1.0 - (broken_deps * 0.3))
    else:
        dep_health = 1.0
    dep_component = 0.03 * dep_health
    
    # 7. Expertise Depth (1%)
    if agent_spec.is_specialist:
        expertise_score = 1.0
    else:
        expertise_score = 0.6
    expertise_component = 0.01 * expertise_score
    
    # 8. Recency Adjustment (-1%)
    if agent_spec.version in ["0.0.1", "0.1.0"]:  # Very new agents
        recency_penalty = 0.05  # -5% penalty
    elif agent_spec.version in ["0.1.x", "0.2.x"]:
        recency_penalty = 0.02  # -2% penalty
    else:
        recency_penalty = 0  # No penalty for stable versions
    
    # Final score
    total_score = (
        cap_component + domain_component + perf_component + layer_component +
        confidence_component + dep_component + expertise_component - recency_penalty
    )
    
    return max(0, min(total_score, 1.0))  # Clamp to [0, 1]
```

**Tier-Based Selection Strategy:**
```yaml
selection_strategy: |
  IF Tier 1 available (≥0.85):
    SELECT top 3 Tier 1 agents (parallel execution)
  ELIF Tier 2 available (0.70-0.85):
    SELECT top 5 Tier 2 agents (seq or parallel based on deps)
  ELIF Tier 3 available (0.50-0.70):
    WARN: "Using fallback agents, quality degraded"
    SELECT top 3 Tier 3 agents
  ELSE:
    FAIL: "No agents available for this problem"
    SUGGEST: "Could you refine your query?"
```

---

### 2. Dependency Resolution Strategy (Enhanced)

**Current Approach:** Simple topological sort

**Problems:**
- Doesn't handle soft dependencies (collaborators) vs hard requirements (dependencies)
- No circular dependency detection with explanation
- Doesn't optimize for parallel execution
- Missing: dependency conflict detection (contradictory outputs)

**Refined Algorithm (v2.0):**

```python
def resolve_dependencies_v2(selected_agents, registry):
    """
    Advanced dependency resolution with conflict detection.
    
    Algorithm:
    1. Build full dependency graph
    2. Detect cycles (with explanation)
    3. Classify edges: hard vs soft
    4. Compute Strongly Connected Components (SCCs)
    5. Topological sort with layer preservation
    6. Identify parallelizable sequences
    7. Detect dependency conflicts (A→B→conflict with C)
    """
    
    # Step 1: Build directed graph
    graph = {}
    edge_types = {}  # 'hard' or 'soft'
    
    for agent in selected_agents:
        graph[agent.id] = []
        # Hard dependencies (must run before)
        for dep in agent.dependencies:
            if dep in registry.agents and any(a.id == dep for a in selected_agents):
                graph[agent.id].append(dep)
                edge_types[(agent.id, dep)] = "hard"
        # Soft dependencies (collaborators, run-after but not required)
        for collab in agent.collaborators:
            if collab in registry.agents and any(a.id == collab for a in selected_agents):
                graph[agent.id].append(collab)
                edge_types[(agent.id, collab)] = "soft"
    
    # Step 2: Cycle detection (DFS)
    def has_cycle(node, visited, rec_stack, path):
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        for neighbor in graph.get(node, []):
            if neighbor not in visited:
                if has_cycle(neighbor, visited, rec_stack, path):
                    return True, path
            elif neighbor in rec_stack:
                cycle_start = path.index(neighbor)
                cycle = path[cycle_start:] + [neighbor]
                return True, cycle
        
        rec_stack.remove(node)
        path.pop()
        return False, []
    
    has_cycle_result = False
    for node in graph:
        if node not in visited := set():
            is_cyclic, cycle = has_cycle(node, visited, set(), [])
            if is_cyclic:
                has_cycle_result = True
                raise RoutingError(f"Circular dependency detected: {' → '.join(cycle)}")
    
    # Step 3: Topological sort with priority
    def topological_sort_with_layers(graph, agents_by_layer):
        """Topological sort + within-layer ordering by relevance"""
        visited = set()
        order = []
        
        def visit(node, path=[]):
            if node in path:
                raise RoutingError(f"Cycle at {node}")
            if node in visited:
                return
            
            path.append(node)
            for neighbor in graph.get(node, []):
                visit(neighbor, path)
            
            visited.add(node)
            order.insert(0, node)  # Prepend so dependencies come first
        
        # Visit in layer order (L0 → L7)
        for layer in sorted(agents_by_layer.keys()):
            for agent_id in agents_by_layer[layer]:
                visit(agent_id)
        
        return order
    
    sorted_order = topological_sort_with_layers(graph, agents_by_layer)
    
    # Step 4: Identify parallelizable sequences
    parallelizable_groups = []
    current_group = []
    
    for i, agent_id in enumerate(sorted_order):
        # Can parallelize if no hard deps on previous agents in group
        can_parallel = all(
            edge_types.get((agent_id, prev_id), "soft") == "soft"
            for prev_id in current_group
        )
        
        if current_group and not can_parallel:
            parallelizable_groups.append(current_group)
            current_group = [agent_id]
        else:
            current_group.append(agent_id)
    
    if current_group:
        parallelizable_groups.append(current_group)
    
    # Step 5: Detect dependency conflicts
    conflicts = []
    for i, agent_a in enumerate(sorted_order):
        for agent_b in sorted_order[i+1:]:
            # Check if A's output conflicts with B's assumptions
            a_outputs = registry.agents[agent_a].outputs if hasattr(registry.agents[agent_a], 'outputs') else []
            b_inputs = registry.agents[agent_b].inputs if hasattr(registry.agents[agent_b], 'inputs') else []
            
            for output in a_outputs:
                for input_ in b_inputs:
                    if output.get('type') and input_.get('type'):
                        if output['type'] != input_['type']:
                            conflicts.append({
                                'from': agent_a,
                                'to': agent_b,
                                'issue': f"Output type mismatch: {output['type']} vs {input_['type']}"
                            })
    
    return {
        'order': sorted_order,
        'groups': parallelizable_groups,
        'conflicts': conflicts,
        'num_sequential': len(parallelizable_groups),
        'max_parallel': max(len(g) for g in parallelizable_groups) if parallelizable_groups else 1,
    }
```

---

### 3. Parallel Execution Policy (Enhanced)

**Current Approach:** Heuristic "if no dependencies, run in parallel"

**Problems:**
- Doesn't account for resource constraints (max N concurrent agents)
- No backpressure handling (API rate limits, memory)
- Missing: priority-based execution (critical agents first)
- No timeout handling for slow agents blocking fast ones

**Refined Policy (v2.0):**

```yaml
parallel_execution_policy:
  version: "2.0"
  
  # Resource constraints
  constraints:
    max_concurrent_agents: 8          # Don't spawn >8 agents at once
    max_concurrent_heavy_agents: 3    # Heavy agents (OSINT, analysis) limited
    memory_limit_per_agent_mb: 512
    api_rate_limit_per_second: 10
    timeout_per_agent_sec: 30
    
  # Priority bucketing
  priority_tiers:
    critical:
      invocation_priority: 1
      resource_reservation: 0.3       # Reserve 30% resources
      examples:
        - planner_agent
        - contradiction_resolver
        - confidence_calibration_agent
    
    high:
      invocation_priority: 2
      resource_reservation: 0.2       # Reserve 20% resources
      examples:
        - psychology_agents          # L1 layer
        - reasoning_agents           # L2-L3 layer
    
    normal:
      invocation_priority: 3
      resource_reservation: 0          # No reservation
      examples:
        - analyst_agents
        - extraction_agents
    
    low:
      invocation_priority: 4
      resource_reservation: 0
      examples:
        - utility_agents
        - monitoring_agents
  
  # Parallelization rules
  can_parallelize:
    same_layer: true                  # Same layer agents can run concurrently
    different_layer_no_deps: true     # Different layers OK if no deps
    heavy_agents: false               # Never parallelize heavy+heavy
    same_external_api: false          # Never parallelize agents hitting same API
  
  # Backpressure handling
  backpressure:
    if_api_rate_limit_hit: "queue & retry"
    if_memory_exceeded: "reduce_parallel_group_size"
    if_timeout_exceeded: "cascade_failure"  # Abort dependent agents
    
  # Example execution plan
  example_plan:
    time_0ms:   [planner_agent]                         # Critical first
    time_50ms:  [psychology_layer_agents×3]             # L1 parallel
    time_100ms: [contradiction_resolver]                # Critical blocker
    time_150ms: [reasoning_agents×5]                    # L2-L3 parallel
    time_200ms: [analyst_agents×6] (if resources)      # Parallel group
    time_500ms: [results aggregation]
    
    total_latency: ~500ms (vs 2500ms if sequential)
    parallelism_factor: 5x speedup
```

---

### 4. Error Recovery & Fallback Routing (Enhanced)

**Current Approach:** "If no agents, fail with error"

**Problems:**
- No graceful degradation when top agents fail mid-execution
- No alternative routing when dependency fails
- Missing: circuit breaker for repeatedly failing agents
- No timeout-based rerouting

**Refined Strategy (v2.0):**

```python
class RobustRoutingEngine:
    """
    Routing with 4-tier error recovery.
    """
    
    def route_with_fallbacks(query, max_retries=3):
        """
        Attempt routing with automatic fallback levels.
        
        Level 1 (Primary): Top-tier agents (≥0.85 relevance)
        Level 2 (Fallback): Second-tier agents (0.70-0.85 relevance)
        Level 3 (Degradation): Third-tier agents (0.50-0.70 relevance) + reduced quality
        Level 4 (Emergency): Any matching agent + degraded mode warning
        """
        
        for attempt in range(max_retries):
            try:
                # First attempt: use all tiers
                tier_selection = "tier_1,2,3" if attempt == 0 else f"tier_{attempt+1},+"
                
                matching_agents = select_agents_by_tier(query, tier_selection)
                
                if not matching_agents:
                    if attempt < max_retries - 1:
                        continue  # Try next tier
                    else:
                        raise RoutingError(f"No agents available after {max_retries} attempts")
                
                # Build plan with this tier
                plan = build_execution_plan(matching_agents)
                return plan
                
            except DependencyError as e:
                # If dependency failed, try without it
                if attempt < max_retries - 1:
                    log.warning(f"Dependency failed: {e}, retrying without")
                    continue
                else:
                    raise
            
            except TimeoutError as e:
                # If agent timed out, route to faster agents
                if attempt < max_retries - 1:
                    log.warning(f"Agent timeout, rerouting to faster agents")
                    query['prefer_tier'] = 'tier_1'  # Fast agents only
                    continue
                else:
                    raise
        
        raise RoutingError(f"Routing failed after {max_retries} attempts")
    
    def circuit_breaker_for_failing_agents(registry):
        """
        Track agent failure rates, open circuit if >threshold.
        
        - If agent fails >3x in 1 hour, mark as DEGRADED
        - If agent fails >10x in 1 hour, mark as UNHEALTHY (exclude from routing)
        - Auto-recovery: mark HEALTHY after 1 hour of success
        """
        
        failure_threshold = {
            'degraded': 3,
            'unhealthy': 10,
            'recovery_window_sec': 3600,
        }
        
        for agent_id, stats in agent_failure_stats.items():
            fail_count = stats['failures_last_hour']
            
            if fail_count >= failure_threshold['unhealthy']:
                registry.agents[agent_id].status = AgentStatus.UNHEALTHY
                log.error(f"Agent {agent_id} marked UNHEALTHY ({fail_count} failures)")
            
            elif fail_count >= failure_threshold['degraded']:
                registry.agents[agent_id].status = AgentStatus.DEGRADED
                log.warning(f"Agent {agent_id} DEGRADED ({fail_count} failures)")
                # Apply 30% relevance penalty
                registry.agents[agent_id].relevance_penalty = 0.3
            
            else:
                registry.agents[agent_id].status = AgentStatus.ACTIVE
                registry.agents[agent_id].relevance_penalty = 0  # Clear penalty
    
    def timeout_based_rerouting(agent_id, timeout_sec=30):
        """
        If agent takes >timeout, switch to faster agents mid-execution.
        """
        if time.time() - start_time > timeout_sec:
            log.warning(f"Agent {agent_id} timeout ({timeout_sec}s), rerouting")
            
            # Get faster alternatives from same category
            slower_agent = registry.get_agent(agent_id)
            alternatives = registry.get_by_category(slower_agent.category)
            faster_alts = [a for a in alternatives 
                          if a.performance_tier in ['tier_1', 'tier_2']]
            
            if faster_alts:
                # Switch to faster agent
                new_agent_id = faster_alts[0].id
                log.info(f"Switched from {agent_id} to {new_agent_id}")
                return new_agent_id
            else:
                # Cancel this agent, skip its output
                log.warning(f"No faster alternatives, canceling {agent_id}")
                return None
```

---

## PART 2: DEEP-DIVE ON ALL 9 CRITICAL GAPS

### Gap Priority Levels
```
🔴 CRITICAL (Block Phase 1) — Must fix before routing goes live
🟠 HIGH (Block Phase 2) — Must fix before CodeSkull integration
🟡 MEDIUM (Block Phase 3) — Must fix before Phase 3+
🟢 LOW (Optional) — Nice to have, can defer
```

---

### Gap 1: 🔴 Agent Registry has NO Python Implementation (CRITICAL)

**Current State:**
- `agents/AGENT_REGISTRY.md` — Pure markdown specification
- Documents discovery + indexing algorithm
- NO executable Python code

**Impact:**
- **Blocking:** Phase 1 routing requires registry to load 155 agents
- Effort: ~2-3 hours to implement
- Risk: LOW (spec is complete)

**Implementation Requirements:**

```python
class AgentRegistry:
    """
    IMPLEMENTATION of AGENT_REGISTRY.md spec.
    
    Responsibilities:
    1. Scan agents/ directory for .md files
    2. Parse YAML frontmatter (from v1.0+ agents)
    3. Extract: id, name, layer, category, capability_tags, dependencies, collaborators
    4. Build indices: capability → agent_ids, layer → agent_ids, category → agent_ids
    5. Build dependency graph: agent_id → [dep1, dep2, ...]
    6. Validate: no broken dependencies (warn on MaySkull gap modules)
    7. Provide lookup methods: get_agent(), get_by_capability(), get_by_layer(), etc.
    """
    
    IMPLEMENTATION_SPEC = {
        'affected_file': 'layer_3_orchestration/agent_registry.py',
        'lines_of_code': '200-300',
        'dependencies': ['pyyaml'],
        'test_coverage': 'unit tests for each index type',
    }
```

**Validation:**
```bash
# After implementation:
$ pytest test_agent_registry.py -v
# Should see:
# test_load_all_agents: PASSED ✓ (155 agents loaded)
# test_capability_index: PASSED ✓ (+40 capabilities indexed)
# test_layer_index: PASSED ✓ (8 layers populated)
# test_dependency_graph: PASSED ✓ (158 nodes, broken deps identified)
```

**Known Issue:** MaySkull gap modules not yet created:
```
Missing hard dependencies:
 - belief_state_store (needed by: memory_agents)
 - ethics_kernel (needed by: governance_gate)
 - simulation_engine (needed by: reality_anchor)
 - [7 more...]
```

**Mitigation:** Registry should WARN but not ERROR on missing gap modules. Agents with missing deps get relevance penalty.

---

### Gap 2: 🔴 CodeSkull is Completely Isolated from Agent Swarm (CRITICAL)

**Current State:**
- CodeSkull IDE: 7-layer stack (Frontend React → Backend Python → 8 engines → LLM)
- Veritaxis agents: 155 specs + 8 thinking engines
- **Zero integration:** No bridges, no shared memory, no communication

**Architecture Review:**
```
CodeSkull (Layer 5 Platform)               Veritaxis (Core Stack)
├─ Intent Engine                           ├─ Psychology Layer (L1)
├─ Execution Engine (8-step)               ├─ Reasoning Layer (L2-L3)
├─ Diff Engine                             ├─ Analysis Layer (L4)
├─ Workspace Awareness                     └─ Memory Layer (L5)
├─ Intent Persistence
└─ Explainability Ledger                  PROBLEM: No bridges between

                  Current: Intent → [Isolated CodeSkull] → Code
                  Needed:  Intent → [Psychology] → [Reasoning] → [CodeSkull] → Code + Audit
```

**Impact:**
- **Blocking Phase 2:** All CodeSkull integration depends on this
- Effort: 3-4 hours for Phase 2 bridge implementation
- Risk: MEDIUM (need to understand CodeSkull mayskull_bridge_v2.py design)

**Missing Connections:**

1. **Psychology → CodeSkull Intent**
   ```
   USER: "Refactor this function to be more async"
   
   Current flow:
   Intent → CodeSkull Intent Engine → [no bias check] → Plan
   
   Required flow:
   Intent → psychology_layer.check_for_biases() → [findings] → CodeSkull Intent Engine → 
   [adjust plan if needed] → Plan
   ```

2. **Reasoning → CodeSkull Execution**
   ```
   Current: CodeSkull executes plan in isolation
   Required: Hook into reasoning layer for:
   - contradiction_resolver: check output assumptions
   - confidence_calibration_agent: confidence scoring on changes
   ```

3. **Memory ← CodeSkull Results**
   ```
   Current: No persistence of code changes or lessons learned
   Required: 
   - episodic_memory_agent: store execution history
   - semantic_memory_agent: extract "we learned this pattern"
   ```

4. **Audit ← CodeSkull**
   ```
   Current: CodeSkull has internal audit trail only
   Required:
   - Governance gate: should this execution have happened?
   - Ethics check: does code respect user privacy?
   - Compliance: is this change auditable?
   ```

**Phase 2 Spec (VeritaxisCodeSkullBridge):**

See INTEGRATION_BLUEPRINT.md for full code. Key interfaces:

```python
bridge = VeritaxisCodeSkullBridge(codeskull_root, veritaxis_root)

# Step 1: Enrich intent with psychology
enriched = await bridge.enhanced_intent_processing(
    intent="Add database query endpoint",
    context={"language": "python", "framework": "fastapi"}
)
# Returns: VeritaxisEnhancedIntentResult with psychol_analysis + risk_concerns

# Step 2: Execute with full integration
report = await bridge.execute_with_veritaxis_integration(
    enriched,
    user_approval=True
)
# Returns: ExecutionReport with full audit trail + lessons learned
```

---

### Gap 3: 🟠 Tool Execution Harness Missing (HIGH)

**Current State:**
- Tools defined: `config/tool_bindings.yaml` (~26 tools)
- Examples: `@tool read_file`, `@tool write_file`, `@tool execute_python`, etc.
- **Problem:** Tools are specs only, not wired to agent invocations

**Tool Inventory:**
```yaml
tools:
  - id: read_file
    agent: web_intelligence_agent
    endpoint: /tools/read_file
    params: [path, encoding]
    
  - id: write_file  
    agent: [code_executor, automated_agent]
    params: [path, content, mode]
    
  - id: execute_python
    agent: code_executor
    params: [code_snippet, timeout_sec]
    
  # [23 more tools...]
```

**Impact:**
- **Blocking Phase 3:** Agents can't actually perform actions without tools
- Effort: 2-3 hours to implement
- Risk: LOW (tools are well-documented)

**Phase 3 Implementation (Tool Execution Harness):**

```python
class ToolExecutor:
    """
    Routes agent tool requests → actual implementations.
    """
    
    def __init__(self, tool_bindings_path):
        self.tools = self._load_tool_bindings(tool_bindings_path)
        self.implementations = self._load_implementations()
    
    async def execute_tool(self, agent_id: str, tool_id: str, params: Dict):
        """
        Execute agent's tool request.
        
        1. Validate: agent_id can call tool_id
        2. Validate: params match schema
        3. Execute: call implementation
        4. Wrap: return ToolResult with status + output
        """
        
        # Check authorization: is this agent allowed to call this tool?
        allowed_agents = self.tools[tool_id]['authorized_agents']
        if agent_id not in allowed_agents:
            raise ToolAuthError(f"Agent {agent_id} not authorized for {tool_id}")
        
        # Check parameters
        schema = self.tools[tool_id]['schema']
        if not self._validate_params(params, schema):
            raise ToolParamError(f"Invalid params for {tool_id}")
        
        # Execute
        try:
            result = await self.implementations[tool_id](**params)
            return ToolResult(
                status="success",
                output=result,
                execution_time_ms=...,
            )
        except Exception as e:
            return ToolResult(
                status="error",
                error=str(e),
                suggestion=self._suggest_alternative_tool(tool_id, error=e),
            )
```

---

### Gap 4: 🟠 Event-Driven Activation Undefined (HIGH)

**Current State:**
- Agents have `invocation` metadata (trigger, priority, layer_position)
- **Problem:** No event bus or scheduler to actually trigger agents

**Example Problem:**
```yaml
# Agent spec says:
invocation:
  trigger: "event_driven"
  event: "on_code_analysis_complete"
  priority: "high"

# But there's no:
# 1. Event bus to publish "code_analysis_complete"
# 2. Subscribers listening for this event
# 3. Scheduler to invoke agent when event fires
```

**Impact:**
- **Blocking Phase 4:** Memory persistence depends on event triggers
- Enables: Reactive architecture (agents respond to events vs polling)
- Effort: 3-4 hours to implement
- Risk: MEDIUM (event systems are complex, need careful design)

**Phase 4+ Implementation (Event Bus):**

```python
class EventBus:
    """
    Publish-subscribe event system for agent activation.
    """
    
    EVENT_REGISTRY = {
        'code_analysis_complete': ['contradiction_resolver', 'confidence_calibration_agent'],
        'security_violation_detected': ['security_kernel', 'governance_gate'],
        'memory_query_received': ['episodic_memory_agent', 'semantic_memory_agent'],
        # [12 more events...]
    }
    
    async def publish(self, event_type: str, payload: Dict):
        """
        Publish event → route to subscribers.
        
        Example:
        await event_bus.publish("code_analysis_complete", {
            "agent_id": "web_intelligence_agent",
            "confidence": 0.92,
            "findings": [...]
        })
        
        Result:
        1. contradiction_resolver invoked with payload
        2. confidence_calibration_agent invoked with payload
        3. Results aggregated + stored to memory
        """
        
        subscribers = self.EVENT_REGISTRY.get(event_type, [])
        results = await asyncio.gather(*[
            invoke_agent(agent_id, payload)
            for agent_id in subscribers
        ])
        
        return results
```

---

### Gap 5: 🟡 Memory Writers Not Implemented (MEDIUM)

**Current State:**
- `episodic_memory_agent`: Spec exists, stores execution history
- `semantic_memory_agent`: Spec exists, learns patterns
- **Problem:** Nothing writes to them; they're read-only agents

**Architecture Problem:**
```
Current:
  execution_engine → [result logged somewhere] ✗ (where?)
  
Required:
  execution_engine → episodic_memory_agent.store(result) ✓
  execution_engine → semantic_memory_agent.learn(pattern) ✓
```

**Impact:**
- **Blocking Phase 4:** Memory persistence requires writers
- No learning across invocations
- Effort: 2-3 hours to implement
- Risk: LOW (straightforward storage architecture)

**Implementation:**

```python
class MemoryWriter:
    """
    Routes execution results → memory agents.
    """
    
    async def store_execution_result(self, execution_report: ExecutionReport):
        """
        Store to episodic memory (execution history).
        
        Fields:
        - timestamp
        - agent_id
        - intent
        - plan
        - result
        - latency_ms
        - success/failure
        - error_trace (if failed)
        """
        
        memory_entry = {
            'timestamp': execution_report.timestamp,
            'agent_id': execution_report.agent_id,
            'intent': execution_report.intent,
            'plan': execution_report.plan,
            'result': execution_report.result,
            'latency_ms': execution_report.latency_ms,
            'status': 'success' if execution_report.success else 'failure',
            'error': execution_report.error if not execution_report.success else None,
        }
        
        await episodic_memory_agent.store(memory_entry)
    
    async def extract_and_store_lessons(self, execution_report: ExecutionReport):
        """
        Extract patterns + store to semantic memory.
        
        Example:
        INPUT: ExecutionReport for "found 3 S3 bucket misconfigs"
        OUTPUT: Learn pattern "S3 bucket misconfiguration detection"
        STORE: semantic_memory_agent.learn({
            'pattern': 'S3ConfigMisdetection',
            'confidence': 0.94,
            'rule': 'if (bucket.public && !bucket.encryption) → critical'
        })
        """
        
        # Extract lessons from result
        lessons = extract_lessons(execution_report)
        
        for lesson in lessons:
            await semantic_memory_agent.learn(lesson)
```

---

### Gap 6: 🟡 Confidence Feedback Loop Missing (MEDIUM)

**Current State:**
- `confidence_calibration_agent`: Scores confidence on reasoning results
- **Problem:** System doesn't learn from calibration gaps

**Example Problem:**
```
Agent says confidence=95% for "this URL is malicious"
Reality: URL was benign
Gap: agent overconfident by 95%

Current: Gap ignored ✗
Required: Learn pattern "this agent overconfident on crypto URLs" ✓
```

**Impact:**
- Confidence scores degrade over time
- No recalibration
- Effort: 2-3 hours to implement
- Risk: LOW (straightforward feedback loop)

**Implementation:**

```python
class ConfidenceCalibrationLoop:
    """
    Learn from confidence prediction gaps.
    """
    
    async def log_outcome(self, prediction: ConfidencePrediction, actual_outcome: bool):
        """
        After verification, record gap.
        
        Example:
        prediction = ConfidencePrediction(
            agent="security_kernel",
            finding="URL is malicious",
            confidence=0.95
        )
        actual_outcome = False  # URL was benign
        
        Gap = 0.95 (predicted confidence) - 0.0 (actual) = 0.95 overconfidence
        """
        
        gap = prediction.confidence - (1.0 if actual_outcome else 0.0)
        
        # Store calibration gap
        await calibration_db.store({
            'agent_id': prediction.agent,
            'finding_type': prediction.finding,
            'gap': gap,
            'timestamp': datetime.now(),
        })
        
        # Update agent calibration model
        if abs(gap) > 0.3:  # >30% error
            log.warning(f"Agent {prediction.agent} miscalibrated by {gap}")
    
    async def recalibrate_agent(self, agent_id: str):
        """
        Periodically recompute agent's confidence bias.
        """
        
        gaps = await calibration_db.get_gaps_for_agent(agent_id)
        avg_gap = np.mean([g['gap'] for g in gaps])
        
        # Apply bias correction
        calibration_factor = 1.0 - (avg_gap * 0.5)
        
        # Update agent's future confidence scores
        registry.agents[agent_id].confidence_calibration = calibration_factor
```

---

### Gap 7: 🟡 Lateral Agent Communication Weak (MEDIUM)

**Current State:**
- Analyst agents run in silos
- No cross-checking between findings
- **Problem:** 2 agents find contradictory results, neither knows

**Example Problem:**
```
web_intelligence_agent: "Company X is hiring" (from job postings)
osint_collectors: "Company X laying off" (from LinkedIn data)

Current: Both results stored separately ✗
Required: contradiction_resolver notices conflict ✓ → alerts user
```

**Impact:**
- Low confidence in findings when analysts disagree
- Effort: 2-3 hours to implement
- Risk: LOW (straightforward consensus protocol)

**Implementation:**

```python
class LateralAnalystCommunication:
    """
    Enable analysts to cross-check findings.
    """
    
    async def cross_check_findings(self, findings_by_agent: Dict[str, List]):
        """
        Run each finding through other analysts for verification.
        
        Example:
        Agent A: "Target runs Apache HTTP Server version 2.4.1"
        Submit to Agent B (vulnerability specialist):
        "Is this a known vuln version?"
        Response: "Yes, CVE-2021-xyz, CVSS 8.6"
        
        Confidence boost: Finding A now has external validation.
        """
        
        for lead_agent, findings in findings_by_agent.items():
            for finding in findings:
                # Route finding to other agents in same category
                validators = self._get_validator_agents(lead_agent)
                
                validations = await asyncio.gather(*[
                    validator.validate(finding)
                    for validator in validators
                ])
                
                # Aggregate evidence
                consensus = {
                    'finding': finding,
                    'validators': len(validations),
                    'confirmations': sum(1 for v in validations if v.confirmed),
                    'contradictions': sum(1 for v in validations if v.contradicts),
                    'confidence': self._compute_consensus_confidence(validations),
                }
                
                return consensus
```

---

### Gap 8: 🟢 10 MaySkull Gap Modules Not Created (LOW - Phase 5)

**Current State:**
- 33 documented modules (engines + agents)
- 10 modules referenced but not implemented

**Missing Modules:**
```yaml
gap_modules:
  1. belief_state_store: Central store for agent beliefs during reasoning
  2. ethics_kernel: Ethics policy evaluation engine
  3. simulation_engine: Counterfactual scenario generation
  4. governance_auditor: Compliance + audit trail
  5. consensus_engine: Multi-agent agreement on findings
  6. memory_compressor: Compress old memories for efficiency
  7. novelty_detector: Flag novel/unusual findings
  8. attention_allocator: Determine where to focus compute
  9. resource_scaler: Scale agents up/down based on load
  10. human_in_loop_manager: Escalation + user feedback
```

**Impact:**
- Not critical for Phase 1-4
- Effort: 2-3 weeks to implement all 10
- Risk: LOW (clear specifications exist)

**Example Implementation (belief_state_store):**

```python
class BeliefStateStore:
    """
    Central Bayesian belief store for ongoing reasoning.
    
    Example:
    During analysis, agents update shared beliefs:
    
    P(URL is malicious | scan_result=suspicious, reputation=low) = 0.82
    P(Server running Apache | headers={'Server': 'Apache/2.4.1'}) = 0.99
    
    Later agents can query: "What do we believe about this URL?"
    """
    
    def __init__(self):
        self.beliefs = {}  # key → Proposition with confidence
    
    def update_belief(self, key: str, proposition: str, confidence: float, source: str):
        """Agent updates shared belief"""
        if key not in self.beliefs:
            self.beliefs[key] = []
        
        self.beliefs[key].append({
            'proposition': proposition,
            'confidence': confidence,
            'source_agent': source,
            'timestamp': datetime.now(),
        })
    
    def query_belief(self, key: str) -> Optional[Belief]:
        """Query current best belief"""
        if key not in self.beliefs:
            return None
        
        # Aggregate all beliefs on this key
        beliefs_list = self.beliefs[key]
        avg_confidence = np.mean([b['confidence'] for b in beliefs_list])
        
        return Belief(
            key=key,
            proposition=beliefs_list[-1]['proposition'],  # Latest
            confidence=avg_confidence,
            sources=[b['source_agent'] for b in beliefs_list],
        )
```

---

### Gap 9: 🟠 Single Points of Failure (HIGH)

**Current State:**
- `contradiction_resolver`: Only 1 agent (if fails, no contradiction detection)
- `confidence_calibration_agent`: Only 1 agent (if fails, no confidence scoring)
- **Problem:** No redundancy for critical functions

**Impact:**
- If contradiction_resolver fails, high-risk decisions proceed unchecked
- Effort: 1-2 hours to identify + document affected agents
- Risk: MEDIUM (need to create agent clones or voting ensemble)

**Solution:**

```yaml
solution:
  approach: "Voting Ensemble"
  
  critical_agents:
    - id: contradiction_resolver
      current_instances: 1
      recommended_instances: 3  # Create 2 clones
      voting_strategy: "majority_consensus"
    
    - id: confidence_calibration_agent
      current_instances: 1
      recommended_instances: 2
      voting_strategy: "conservative" (pick lowest confidence)
  
  implementation:
    - Clone contradiction_resolver.md → contradiction_resolver_replica_1/2
    - Update dependencies to all 3 versions
    - Add voting layer: choose majority vote
    - Update routing to select all 3 when contradiction detection needed
```

---

## SUMMARY TABLE: All 9 Gaps

| # | Gap | Priority | Blocks | Effort | Implementation |
|---|---|---|---|---|---|
| 1 | AgentRegistry Python impl | 🔴 CRITICAL | Phase 1 | 2-3h | layer_3_orchestration/agent_registry.py |
| 2 | CodeSkull isolation | 🔴 CRITICAL | Phase 2 | 3-4h | layer_5_platforms/codesk_ide/veritaxis_bridge.py |
| 3 | Tool execution harness | 🟠 HIGH | Phase 3 | 2-3h | layer_3_orchestration/tool_executor.py |
| 4 | Event-driven activation | 🟠 HIGH | Phase 4 | 3-4h | layer_3_orchestration/event_bus.py |
| 5 | Memory writers | 🟡 MEDIUM | Phase 4 | 2-3h | layer_3_agents/memory/memory_writer.py |
| 6 | Confidence feedback loop | 🟡 MEDIUM | Phase 4+ | 2-3h | layer_3_orchestration/confidence_calibrator.py |
| 7 | Lateral agent comm | 🟡 MEDIUM | Phase 4+ | 2-3h | layer_3_orchestration/lateral_comm.py |
| 8 | MaySkull gap modules (10) | 🟢 LOW | Phase 5 | 2-3w | various, stubs in Phase 1-4 |
| 9 | Single points of failure | 🟠 HIGH | Phase 1+ | 1-2h | Create 2 clones of critical agents |

---

## Recommended Implementation Sequence

### **Week 1 (Immediate: Phase 1-2)**
1. **Monday-Tuesday:** Close Gap 1 (AgentRegistry) — CRITICAL
2. **Wednesday:** Close Gap 9 (Single points of failure) — Quick win
3. **Thursday-Friday:** Close Gap 2 (CodeSkull bridge) — CRITICAL

### **Week 2 (Phase 3-4)**
4. **Monday:** Close Gap 3 (Tool executor)
5. **Tuesday:** Close Gap 4 (Event bus)
6. **Wednesday:** Close Gap 5 (Memory writers)
7. **Thursday:** Integration + test everything
8. **Friday:** Deploy & validate

### **Week 3-4 (Phase 4+)**
9. **Gap 6-7:** Confidence loop + lateral communication
10. **Gap 8:** MaySkull gap modules (phased)

---

## Success Criteria (Post-Refinements)

- [ ] Capability scoring: Tier-based selection with 8 components
- [ ] Dependency resolution: No cycles, parallelizable groups identified
- [ ] Parallel execution: Max 8 concurrent agents, priority-based
- [ ] Error recovery: 4-tier fallback with circuit breaker
- [ ] All 9 gaps documented with implementation specs
- [ ] All gaps classified by priority + effort + blocking dependencies
- [ ] Ready for Phase 1 implementation

---

## Next Step

**User Ready?** Proceed with **Phase 1 Implementation**:
1. Create `layer_3_orchestration/` folder
2. Implement `agent_registry.py` (Close Gap 1)
3. Run tests: `pytest test_agent_registry.py -v`
4. Verify: 155 agents loaded + indexed
5. Proceed to agent_routing.py (Close Gaps 1+9)

**OR** Iterate on architecture with more refinements?
