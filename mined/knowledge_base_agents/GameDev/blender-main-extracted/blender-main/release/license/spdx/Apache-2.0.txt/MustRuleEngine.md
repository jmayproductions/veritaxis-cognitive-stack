# AGENT: MustRuleEngine

## Metadata
- **Domain:** decision
- **Confidence:** 0.90
- **Source entities:** bd3d133b
- **Description:** Auto-synthesized logic_rule agent (domain: decision, confidence: 0.90)

## ROLE
Auto-synthesized logic_rule agent (domain: decision, confidence: 0.90)

## INPUTS
- trigger_event
- context

## OUTPUT
decision_or_action

## RULES
- Process: must
- Process: should
- Process: otherwise
- Process: Unless

## FAIL-SAFES
- IF confidence < 0.5 → flag for human review
- IF input missing required field → raise validation error
- IF rule conflict detected → escalate to conflict_resolution engine

## LOG DESTINATION
agent_logs/mustruleengine.log
