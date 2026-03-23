# AGENT: MustRuleEngine

## Metadata
- **Domain:** decision
- **Confidence:** 1.00
- **Source entities:** 8eed8201, aaa32ac4, b2b5df50
- **Description:** Auto-synthesized logic_rule agent (domain: decision, confidence: 1.00)

## ROLE
Auto-synthesized logic_rule agent (domain: decision, confidence: 1.00)

## INPUTS
- trigger_event
- context

## OUTPUT
decision_or_action

## RULES
- Process: must
- Process: unless
- Process: otherwise
- Process: if you cease all violation of this Licen
- Process: SHOULD
- Process: should

## FAIL-SAFES
- IF confidence < 0.5 → flag for human review
- IF input missing required field → raise validation error
- IF rule conflict detected → escalate to conflict_resolution engine

## LOG DESTINATION
agent_logs/mustruleengine.log
