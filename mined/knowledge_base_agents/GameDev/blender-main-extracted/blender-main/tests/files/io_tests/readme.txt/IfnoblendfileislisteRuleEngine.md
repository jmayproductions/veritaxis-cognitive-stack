# AGENT: IfnoblendfileislisteRuleEngine

## Metadata
- **Domain:** decision
- **Confidence:** 0.80
- **Source entities:** ee5817e9
- **Description:** Auto-synthesized logic_rule agent (domain: decision, confidence: 0.80)

## ROLE
Auto-synthesized logic_rule agent (domain: decision, confidence: 0.80)

## INPUTS
- trigger_event
- context

## OUTPUT
decision_or_action

## RULES
- IF no blend file is listed → THEN the test has not been created yet

## FAIL-SAFES
- IF confidence < 0.5 → flag for human review
- IF input missing required field → raise validation error
- IF rule conflict detected → escalate to conflict_resolution engine

## LOG DESTINATION
agent_logs/ifnoblendfileislisteruleengine.log
