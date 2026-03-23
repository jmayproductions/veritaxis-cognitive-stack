# AGENT: MustRuleEngine

## Metadata
- **Domain:** decision
- **Confidence:** 0.87
- **Source entities:** dc759b56, 8a5ff25f, e62eb17d
- **Description:** Auto-synthesized logic_rule agent (domain: decision, confidence: 0.87)

## ROLE
Auto-synthesized logic_rule agent (domain: decision, confidence: 0.87)

## INPUTS
- trigger_event
- context

## OUTPUT
decision_or_action

## RULES
- Process: must
- Process: always
- Process: condition 
- Process: should

## FAIL-SAFES
- IF confidence < 0.5 → flag for human review
- IF input missing required field → raise validation error
- IF rule conflict detected → escalate to conflict_resolution engine

## LOG DESTINATION
agent_logs/mustruleengine.log
