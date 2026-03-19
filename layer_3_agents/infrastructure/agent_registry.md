---
id: agent_registry
name: AgentRegistry
version: 1.0.0
type: agent
layer: infrastructure
category: discovery
status: active
model: null
capability_tags:
  - agent_discovery
  - metadata_indexing
  - capability_matching
dependencies: []
collaborators:
  - planner_agent
  - capability_router
invocation:
  trigger: startup
  layer_position: null
  parallel: false
  priority: critical
---

# AgentRegistry

## ROLE

Discover all agent specs, index their metadata, and serve capability queries at runtime. 
Single source of truth for which agents exist, what they do, and how to invoke them.

## INPUTS

```json
{
  "query_type": "all_agents | by_capability | by_layer | by_category | search",
  "filters": {
    "capability_tags": ["string — filter by tags (optional)"],
    "layer": "string — filter by layer (optional)",
    "category": "string — filter by category (optional)",
    "status": "active | draft | deprecated (optional)"
  }
}
```

## PROCESS

### Step 1: Agent Discovery (Startup Only)

At startup, scan agent directory tree:
- Walk all directories under `/agents/`
- Find all `.md` files
- Parse YAML frontmatter from each file
- Extract: id, name, version, type, layer, category, status, capability_tags, dependencies, collaborators

### Step 2: Metadata Indexing

For each discovered agent, build in-memory index:
- By agent_id (fast lookup)
- By capability_tags (for planner queries)
- By layer_position (for ordering)
- By category (for filtering)
- By collaborators (for dependency analysis)

Store in data structure:
```python
index = {
  "agents_by_id": {agent_id: metadata},
  "agents_by_capability": {tag: [agent_ids]},
  "agents_by_layer": {layer: [agent_ids]},
  "agents_by_category": {category: [agent_ids]},
  "dependency_graph": {agent_id: [dep_ids]},
}
```

### Step 3: Validation

Validate against constraints:
- All agent IDs are unique (no duplicates)
- No circular dependencies (agent A depends on B which depends on A)
- All referenced collaborators exist in registry
- All dependencies are satisfied

If validation fails: log warnings, continue (use graceful degradation)

### Step 4: Query Processing

For each query, execute corresponding lookup:

**Query: all_agents**
- Return list of all agents with metadata

**Query: by_capability**
- Look up `filters.capability_tags` in index
- Return agents matching ANY tag (union)

**Query: by_layer**
- Look up `filters.layer` in index
- Return agents ordered by layer_position

**Query: by_category**
- Return agents matching category

**Query: search**
- Full-text search on agent name + description (slow, use sparingly)

### Step 5: Cache Management

Keep index in memory for fast repeated queries. Refresh on demand if agents change (not typical during runtime).

Support periodic writes to disk for persistence:
- Save indexed metadata to JSON
- Enables fast startup on reload

## OUTPUTS

```json
{
  "query_type": "string",
  "total_found": "int",
  "agents": [
    {
      "id": "string",
      "name": "string",
      "version": "string",
      "layer": "string",
      "category": "string",
      "status": "string",
      "capability_tags": ["string"],
      "dependencies": ["string"],
      "collaborators": ["string"]
    }
  ],
  "cache_hit": "bool — whether this was served from cache"
}
```

## TOOLS

- file_scanner — walk directory tree and find MD files
- yaml_parser — parse YAML frontmatter

## MEMORY HOOKS

- READS: none (immutable at startup)
- WRITES: none (acts as read-only registry service)

## FAILURE MODES

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Malformed YAML | YAML parse error on file | Log warning, skip agent, continue |
| Missing agent | Referenced in dependency but not found | Log error, mark as broken_dependency |
| Circular deps | Cycle detected in graph | Log error, exclude agents from cycle, alert |
| Directory scan fails | Permission denied or path not found | Log error, proceed with cached index if available |
| Corrupted cache file | JSON parse fails on cached data | Clear cache, rescan directory |

## SELF-IMPROVEMENT HOOK

- **Metric tracked:** query latency (time to return results)
- **Adjustment mechanism:** if queries exceed 100ms, rebuild index structure for faster lookups
- **Feedback source:** runtime performance monitoring

