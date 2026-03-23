# AGENT: MustRuleEngine

## Metadata
- **Domain:** decision
- **Confidence:** 1.00
- **Source entities:** ed708e3e, 720eb429, 87f956b4, a7791951, 28bace9b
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
- Process: OTHERWISE
- Process: If You distribute Covered Software in Ex
- Process: Unless

## FAIL-SAFES
- IF confidence < 0.5 → flag for human review
- IF input missing required field → raise validation error
- IF rule conflict detected → escalate to conflict_resolution engine

## LOG DESTINATION
agent_logs/mustruleengine.log
