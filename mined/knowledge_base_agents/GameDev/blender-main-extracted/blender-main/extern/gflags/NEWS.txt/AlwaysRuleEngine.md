# AGENT: AlwaysRuleEngine

## Metadata
- **Domain:** decision
- **Confidence:** 0.90
- **Source entities:** f2404bb2
- **Description:** Auto-synthesized logic_rule agent (domain: decision, confidence: 0.90)

## ROLE
Auto-synthesized logic_rule agent (domain: decision, confidence: 0.90)

## INPUTS
- trigger_event
- context

## OUTPUT
decision_or_action

## RULES
- Process: ->
- Process: always
- Process: never
- Process: should

## FAIL-SAFES
- IF confidence < 0.5 → flag for human review
- IF input missing required field → raise validation error
- IF rule conflict detected → escalate to conflict_resolution engine

## LOG DESTINATION
agent_logs/alwaysruleengine.log
