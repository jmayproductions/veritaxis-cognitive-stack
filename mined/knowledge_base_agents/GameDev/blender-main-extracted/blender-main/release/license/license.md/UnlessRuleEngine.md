# AGENT: UnlessRuleEngine

## Metadata
- **Domain:** decision
- **Confidence:** 0.80
- **Source entities:** 02439a7a, 1d98f2d0, 6d94cef7
- **Description:** Auto-synthesized logic_rule agent (domain: decision, confidence: 0.80)

## ROLE
Auto-synthesized logic_rule agent (domain: decision, confidence: 0.80)

## INPUTS
- trigger_event
- context

## OUTPUT
decision_or_action

## RULES
- Process: UNLESS
- Process: SHOULD
- Process: otherwise
- Process: OTHERWISE
- Process: unless
- Process: Should

## FAIL-SAFES
- IF confidence < 0.5 → flag for human review
- IF input missing required field → raise validation error
- IF rule conflict detected → escalate to conflict_resolution engine

## LOG DESTINATION
agent_logs/unlessruleengine.log
