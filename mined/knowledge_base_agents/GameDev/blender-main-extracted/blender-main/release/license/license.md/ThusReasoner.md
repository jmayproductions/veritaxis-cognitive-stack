# AGENT: ThusReasoner

## Metadata
- **Domain:** analysis
- **Confidence:** 0.90
- **Source entities:** f5b0a91e, f117b550, c97845f9
- **Description:** Auto-synthesized reasoning_pattern agent (domain: analysis, confidence: 0.90)

## ROLE
Auto-synthesized reasoning_pattern agent (domain: analysis, confidence: 0.90)

## INPUTS
- claims
- evidence

## OUTPUT
reasoned_conclusion

## RULES
- Apply general reasoning
- Apply deductive reasoning

## FAIL-SAFES
- IF confidence < 0.5 → flag for human review
- IF input missing required field → raise validation error
- IF rule conflict detected → escalate to conflict_resolution engine

## LOG DESTINATION
agent_logs/thusreasoner.log
