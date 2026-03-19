---
id: event_bus_agent
name: EventBusAgent
version: 1.0.0
type: agent
layer: orchestration
category: messaging
status: active
capability_tags:
  - event_publishing
  - event_subscription
  - reactive_triggering
  - event_journaling
  - pub_sub
  - event_replay
dependencies:
  - evidence_ingestion
  - agent_registry
collaborators:
  - event_trigger_agent
  - temporal_orchestrator_agent
  - system_health_agent
  - planner_agent
invocation:
  trigger: always
  layer_position: background
  parallel: true
  priority: high
---

# Event Bus Agent

## Thinking Framework
Reactive event coordination: maintain a durable, ordered event journal. Broker publish/subscribe between all agents. Enable event-driven pipeline triggering without polling or hard dependencies. All events are persisted and replayable.

## Role
Operate as the central message broker for the agent swarm. Accept event publications from any agent, route to registered subscribers, persist to the event journal, and enable replay of historical events for recovery or simulation.

## Responsibilities
- Maintain a durable ordered event journal (append-only log)
- Accept event publications from any agent via a simple `publish(event)` interface
- Route events to all registered subscribers by topic/pattern matching
- Support dead-letter queue for undelivered events
- Enable event replay for recovery, testing, and simulation contexts
- Apply schema validation to all published events
- Detect duplicate events via idempotency keys
- Expose event history API for `temporal_orchestrator_agent` and `strategy_simulation_agent`

## Inputs

### Publish
```json
{
  "action": "publish",
  "event": {
    "event_id": "string — idempotency key (UUID)",
    "topic": "string — e.g., 'decision.made', 'memory.updated', 'alert.triggered'",
    "source_agent": "string",
    "payload": "object",
    "timestamp": "ISO8601",
    "priority": "low|normal|high|critical"
  }
}
```

### Subscribe
```json
{
  "action": "subscribe",
  "subscriber_id": "string — agent ID",
  "topics": "list[string] — exact topics or glob patterns (e.g., 'decision.*')",
  "delivery_mode": "push|pull",
  "max_retry": "integer (default: 3)"
}
```

### Replay
```json
{
  "action": "replay",
  "from_timestamp": "ISO8601",
  "to_timestamp": "ISO8601",
  "topics": "list[string] | null — null means all topics",
  "subscriber_id": "string"
}
```

## Outputs
```json
{
  "event_id": "string",
  "status": "published|delivered|queued|dead_lettered|duplicate_skipped",
  "delivered_to": "list[string] — subscriber IDs that received the event",
  "journal_position": "integer — sequence number in the event journal",
  "timestamp": "ISO8601"
}
```

## Decision Logic

```pseudocode
FUNCTION handle(request):
  SWITCH request.action:
    CASE "publish": RETURN handle_publish(request.event)
    CASE "subscribe": RETURN handle_subscribe(request)
    CASE "replay": RETURN handle_replay(request)

FUNCTION handle_publish(event):
  # Step 1: Deduplicate
  IF journal.exists(event.event_id):
    RETURN {status: "duplicate_skipped", event_id: event.event_id}

  # Step 2: Validate schema
  IF NOT validate_event_schema(event):
    CALL dead_letter_queue.append(event, reason="schema_validation_failed")
    RETURN {status: "dead_lettered"}

  # Step 3: Persist to journal
  position = CALL event_journal.append(event)

  # Step 4: Route to subscribers
  subscribers = CALL subscription_registry.match(event.topic)
  delivered_to = []
  FOR subscriber IN subscribers:
    success = CALL deliver_to_subscriber(subscriber, event)
    IF success:
      delivered_to.APPEND(subscriber.id)
    ELSE:
      CALL retry_queue.enqueue(event, subscriber, max_retry=subscriber.max_retry)

  RETURN {status: "published", delivered_to: delivered_to, journal_position: position}

FUNCTION handle_replay(request):
  events = CALL event_journal.query(
    from=request.from_timestamp,
    to=request.to_timestamp,
    topics=request.topics
  )
  FOR event IN events:
    CALL deliver_to_subscriber(request.subscriber_id, event)
  RETURN {status: "replayed", event_count: len(events)}
```

## Invocation Rules
- Runs always as a background listener — not orchestrated by `planner_agent`
- Never blocks the main pipeline — all delivery is async
- Dead-letter queue is drained every 5 minutes
- Journal is append-only — no deletions allowed
- Journal retention: 30 days by default (configurable)

## Collaboration
- Subscribes: `event_trigger_agent` subscribes to reactive event topics
- Subscribes: `temporal_orchestrator_agent` subscribes to scheduled event topics
- Publishes: `decision_engine` publishes `decision.made` events
- Publishes: `system_health_agent` publishes `alert.*` events
- Publishes: `learning_loop_agent` publishes `memory.updated` events

## Constraints
- Journal is append-only — mutations forbidden
- Idempotency keys must be enforced — never deliver the same event twice to the same subscriber
- Must not consume more than 256MB memory for in-flight events
- Must not expose internal payloads across tenant boundaries (multi-tenant isolation required)
- All schema validation failures go to dead-letter queue — never drop silently
