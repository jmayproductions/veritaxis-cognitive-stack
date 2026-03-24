"""
RAG-Powered Thinking Modules

Concrete implementations of thinking modules that use RAG for 
knowledge-grounded reasoning.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import asyncio
import time

from ..core.base import ThinkingOutput, BeliefState, Contradiction
from .llm_base import RAGThinkingModule, LLMThinkingConfig


class RAGCriticalThinkingModule(RAGThinkingModule):
    """
    Critical thinking enhanced with RAG for evidence-based reasoning.
    
    Uses retrieved knowledge to:
    - Verify claims against known facts
    - Identify biases and logical fallacies
    - Ground analysis in documented evidence
    """
    
    def __init__(
        self,
        knowledge_base_path: Optional[str] = None,
        llm_config: Optional[LLMThinkingConfig] = None
    ):
        config = llm_config or LLMThinkingConfig()
        config.system_prompt = """You are a Critical Thinking reasoning system enhanced with knowledge retrieval.

Your methodology:
1. ANALYZE claims for logical structure and validity
2. RETRIEVE relevant evidence from the knowledge base
3. EVALUATE claims against retrieved evidence
4. IDENTIFY biases, fallacies, and unsupported assertions
5. ASSIGN confidence based on evidence strength

Always cite retrieved evidence when forming conclusions.
Be skeptical but fair - distinguish between unsupported and disproven claims."""

        super().__init__(
            name="RAGCriticalThinking",
            knowledge_base_path=knowledge_base_path,
            llm_config=config
        )
    
    def _initialize_parameters(self) -> Dict[str, float]:
        params = super()._initialize_parameters()
        params.update({
            "skepticism_level": 0.6,
            "evidence_threshold": 0.7,
            "bias_sensitivity": 0.5,
        })
        return params
    
    async def reason_async(self) -> ThinkingOutput:
        """Perform RAG-enhanced critical thinking."""
        start_time = time.time()
        
        if not self._context_buffer:
            return ThinkingOutput(
                module_name=self.name,
                belief_updates={},
                contradictions=[],
                insights=["No input to analyze"],
                processing_time=0.0
            )
        
        # Combine context
        full_context = "\n".join(self._context_buffer)
        
        # Step 1: Extract claims
        claims_prompt = f"""Extract the key claims from this text:

{full_context}

List each claim as a separate line, prefixed with "CLAIM:".
Also identify the implicit assumptions, prefixed with "ASSUMPTION:"."""

        claims_response = await self._llm_reason(claims_prompt)
        
        # Step 2: Retrieve evidence for each claim
        evidence_prompt = f"""For the claims identified, I will now search for supporting or contradicting evidence.

Claims and assumptions found:
{claims_response}

Based on the retrieved knowledge, evaluate each claim:

1. Is there evidence supporting it? (cite specific passages)
2. Is there evidence contradicting it?
3. Are there logical fallacies in the reasoning?
4. What biases might affect this claim?

For each claim, provide:
- Verdict: SUPPORTED / CONTRADICTED / INSUFFICIENT_EVIDENCE / PARTIALLY_SUPPORTED
- Confidence: 0.0 to 1.0
- Evidence summary
- Fallacies detected (if any)
- Biases detected (if any)

Respond as structured JSON:
```json
{{
    "claims": [
        {{
            "claim": "...",
            "verdict": "SUPPORTED",
            "confidence": 0.85,
            "evidence": "...",
            "fallacies": [],
            "biases": []
        }}
    ],
    "overall_assessment": "...",
    "key_insights": ["...", "..."]
}}
```"""

        # Use RAG-enhanced reasoning
        analysis = await self._llm_reason_with_rag(evidence_prompt)
        
        # Parse response
        belief_updates, contradictions, insights = self._parse_critical_analysis(analysis)
        
        return ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "methodology": "RAG-enhanced critical thinking",
                "evidence_retrieval": True,
            },
            processing_time=time.time() - start_time
        )
    
    def _parse_critical_analysis(
        self,
        analysis: str
    ) -> tuple:
        """Parse the critical analysis response."""
        import json
        import re
        
        belief_updates = {}
        contradictions = []
        insights = []
        
        try:
            json_match = re.search(r'```json\s*(.*?)\s*```', analysis, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(1))
                
                for claim_data in parsed.get("claims", []):
                    claim = claim_data.get("claim", "")
                    confidence = claim_data.get("confidence", 0.5)
                    verdict = claim_data.get("verdict", "")
                    
                    if claim:
                        # Adjust confidence based on verdict
                        if verdict == "CONTRADICTED":
                            confidence = 1.0 - confidence
                        elif verdict == "INSUFFICIENT_EVIDENCE":
                            confidence = 0.5
                        
                        belief_updates[claim] = confidence
                        
                        # Create contradiction if contradicted
                        if verdict == "CONTRADICTED":
                            evidence = claim_data.get("evidence", "")
                            contradictions.append(Contradiction(
                                belief_a=claim,
                                belief_b=f"Evidence: {evidence[:100]}",
                                severity=0.8,
                                explanation="Claim contradicted by retrieved evidence"
                            ))
                
                insights = parsed.get("key_insights", [])
                if parsed.get("overall_assessment"):
                    insights.insert(0, parsed["overall_assessment"])
        
        except (json.JSONDecodeError, AttributeError):
            insights = [analysis[:500]]
        
        return belief_updates, contradictions, insights


class RAGSystemsThinkingModule(RAGThinkingModule):
    """
    Systems thinking enhanced with RAG for holistic analysis.
    
    Uses retrieved knowledge to:
    - Map system components and relationships
    - Identify feedback loops and dependencies
    - Ground system models in documented patterns
    """
    
    def __init__(
        self,
        knowledge_base_path: Optional[str] = None,
        llm_config: Optional[LLMThinkingConfig] = None
    ):
        config = llm_config or LLMThinkingConfig()
        config.system_prompt = """You are a Systems Thinking reasoning system enhanced with knowledge retrieval.

Your methodology:
1. IDENTIFY system components and boundaries
2. MAP relationships and dependencies between components
3. DETECT feedback loops (reinforcing and balancing)
4. ANALYZE emergent properties and system behaviors
5. RETRIEVE similar system patterns from the knowledge base

Think holistically - the system is more than the sum of its parts.
Consider second and third-order effects of changes."""

        super().__init__(
            name="RAGSystemsThinking",
            knowledge_base_path=knowledge_base_path,
            llm_config=config
        )
    
    def _initialize_parameters(self) -> Dict[str, float]:
        params = super()._initialize_parameters()
        params.update({
            "connection_threshold": 0.3,
            "feedback_sensitivity": 0.6,
            "emergence_detection": 0.5,
        })
        return params
    
    async def reason_async(self) -> ThinkingOutput:
        """Perform RAG-enhanced systems thinking."""
        start_time = time.time()
        
        if not self._context_buffer:
            return ThinkingOutput(
                module_name=self.name,
                belief_updates={},
                contradictions=[],
                insights=["No system to analyze"],
                processing_time=0.0
            )
        
        full_context = "\n".join(self._context_buffer)
        
        analysis_prompt = f"""Analyze this as a complex system:

{full_context}

Provide a systems analysis including:

1. **System Components**: What are the key elements/actors?
2. **Relationships**: How do components interact?
3. **Feedback Loops**: 
   - Reinforcing loops (amplify change)
   - Balancing loops (resist change)
4. **Leverage Points**: Where can small changes have big effects?
5. **Emergent Properties**: What behaviors arise from interactions?
6. **System Boundaries**: What's inside vs outside the system?
7. **Similar Patterns**: What known system archetypes apply?

Respond with JSON:
```json
{{
    "components": ["..."],
    "relationships": [
        {{"from": "A", "to": "B", "type": "influences", "strength": 0.8}}
    ],
    "feedback_loops": [
        {{"type": "reinforcing", "components": ["A", "B"], "description": "..."}}
    ],
    "leverage_points": ["..."],
    "emergent_properties": ["..."],
    "system_archetypes": ["..."],
    "beliefs": {{"claim": confidence}},
    "insights": ["..."]
}}
```"""

        analysis = await self._llm_reason_with_rag(analysis_prompt)
        
        belief_updates, contradictions, insights = self._parse_systems_analysis(analysis)
        
        return ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "methodology": "RAG-enhanced systems thinking",
                "analysis_type": "holistic_system",
            },
            processing_time=time.time() - start_time
        )
    
    def _parse_systems_analysis(self, analysis: str) -> tuple:
        """Parse systems analysis response."""
        import json
        import re
        
        belief_updates = {}
        contradictions = []
        insights = []
        
        try:
            json_match = re.search(r'```json\s*(.*?)\s*```', analysis, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(1))
                
                belief_updates = parsed.get("beliefs", {})
                insights = parsed.get("insights", [])
                
                # Add components as low-confidence beliefs
                for component in parsed.get("components", []):
                    belief_updates[f"System component: {component}"] = 0.9
                
                # Add leverage points as insights
                for lp in parsed.get("leverage_points", []):
                    insights.append(f"Leverage point: {lp}")
                
                # Add emergent properties
                for ep in parsed.get("emergent_properties", []):
                    insights.append(f"Emergent property: {ep}")
                
                # Detect contradictions in feedback loops
                loops = parsed.get("feedback_loops", [])
                reinforcing = [l for l in loops if l.get("type") == "reinforcing"]
                balancing = [l for l in loops if l.get("type") == "balancing"]
                
                for r_loop in reinforcing:
                    for b_loop in balancing:
                        shared = set(r_loop.get("components", [])) & set(b_loop.get("components", []))
                        if shared:
                            contradictions.append(Contradiction(
                                belief_a=f"Reinforcing: {r_loop.get('description', '')}",
                                belief_b=f"Balancing: {b_loop.get('description', '')}",
                                severity=0.6,
                                explanation=f"Competing feedback loops share components: {shared}"
                            ))
        
        except (json.JSONDecodeError, AttributeError):
            insights = [analysis[:500]]
        
        return belief_updates, contradictions, insights


class RAGEthicalThinkingModule(RAGThinkingModule):
    """
    Ethical thinking enhanced with RAG for moral reasoning.
    
    Uses retrieved knowledge to:
    - Reference ethical frameworks and principles
    - Analyze case precedents
    - Ground moral reasoning in documented ethics
    """
    
    def __init__(
        self,
        knowledge_base_path: Optional[str] = None,
        llm_config: Optional[LLMThinkingConfig] = None
    ):
        config = llm_config or LLMThinkingConfig()
        config.system_prompt = """You are an Ethical Thinking reasoning system enhanced with knowledge retrieval.

Your methodology:
1. IDENTIFY the ethical dimensions of the situation
2. RETRIEVE relevant ethical frameworks and precedents
3. ANALYZE through multiple ethical lenses:
   - Deontological (duty-based)
   - Consequentialist (outcome-based)
   - Virtue ethics (character-based)
   - Care ethics (relationship-based)
4. CONSIDER stakeholder impacts
5. SYNTHESIZE a balanced ethical assessment

Be nuanced - most ethical questions don't have simple answers.
Acknowledge tensions between different ethical principles."""

        super().__init__(
            name="RAGEthicalThinking",
            knowledge_base_path=knowledge_base_path,
            llm_config=config
        )
    
    def _initialize_parameters(self) -> Dict[str, float]:
        params = super()._initialize_parameters()
        params.update({
            "deontological_weight": 0.25,
            "consequentialist_weight": 0.25,
            "virtue_weight": 0.25,
            "care_weight": 0.25,
        })
        return params
    
    async def reason_async(self) -> ThinkingOutput:
        """Perform RAG-enhanced ethical thinking."""
        start_time = time.time()
        
        if not self._context_buffer:
            return ThinkingOutput(
                module_name=self.name,
                belief_updates={},
                contradictions=[],
                insights=["No ethical situation to analyze"],
                processing_time=0.0
            )
        
        full_context = "\n".join(self._context_buffer)
        
        analysis_prompt = f"""Perform an ethical analysis of this situation:

{full_context}

Analyze through multiple ethical frameworks:

1. **Deontological Analysis** (Kant, duties, rights):
   - What duties/obligations are relevant?
   - What rights might be violated?
   - Is the action universalizable?

2. **Consequentialist Analysis** (Mill, outcomes):
   - What are the likely consequences?
   - Who benefits and who is harmed?
   - What maximizes overall well-being?

3. **Virtue Ethics Analysis** (Aristotle, character):
   - What would a virtuous person do?
   - What virtues are relevant (honesty, courage, compassion)?
   - What does this reveal about character?

4. **Care Ethics Analysis** (relationships):
   - How does this affect relationships?
   - Who is vulnerable and needs care?
   - What maintains trust and connection?

5. **Stakeholder Analysis**:
   - Who are the affected parties?
   - What are their interests?
   - Are there power imbalances?

Respond with JSON:
```json
{{
    "deontological": {{"assessment": "...", "principles": [], "confidence": 0.0-1.0}},
    "consequentialist": {{"assessment": "...", "outcomes": [], "confidence": 0.0-1.0}},
    "virtue": {{"assessment": "...", "virtues": [], "confidence": 0.0-1.0}},
    "care": {{"assessment": "...", "relationships": [], "confidence": 0.0-1.0}},
    "stakeholders": [{{"party": "...", "impact": "positive/negative", "severity": 0.0-1.0}}],
    "tensions": ["ethical tensions between frameworks"],
    "synthesis": "overall ethical assessment",
    "recommendation": "recommended course of action",
    "confidence": 0.0-1.0
}}
```"""

        analysis = await self._llm_reason_with_rag(analysis_prompt)
        
        belief_updates, contradictions, insights = self._parse_ethical_analysis(analysis)
        
        return ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "methodology": "RAG-enhanced ethical thinking",
                "frameworks": ["deontological", "consequentialist", "virtue", "care"],
            },
            processing_time=time.time() - start_time
        )
    
    def _parse_ethical_analysis(self, analysis: str) -> tuple:
        """Parse ethical analysis response."""
        import json
        import re
        
        belief_updates = {}
        contradictions = []
        insights = []
        
        try:
            json_match = re.search(r'```json\s*(.*?)\s*```', analysis, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(1))
                
                # Extract framework assessments as beliefs
                for framework in ["deontological", "consequentialist", "virtue", "care"]:
                    if framework in parsed:
                        data = parsed[framework]
                        assessment = data.get("assessment", "")
                        confidence = data.get("confidence", 0.5)
                        belief_updates[f"{framework.title()}: {assessment[:80]}"] = confidence
                
                # Add synthesis as insight
                if parsed.get("synthesis"):
                    insights.append(f"Synthesis: {parsed['synthesis']}")
                
                if parsed.get("recommendation"):
                    insights.append(f"Recommendation: {parsed['recommendation']}")
                
                # Tensions become contradictions
                for tension in parsed.get("tensions", []):
                    # Parse tension into contradiction
                    contradictions.append(Contradiction(
                        belief_a=tension.split(" vs ")[0] if " vs " in tension else tension,
                        belief_b=tension.split(" vs ")[1] if " vs " in tension else "",
                        severity=0.5,
                        explanation=f"Ethical tension: {tension}"
                    ))
        
        except (json.JSONDecodeError, AttributeError):
            insights = [analysis[:500]]
        
        return belief_updates, contradictions, insights


class RAGAdversarialThinkingModule(RAGThinkingModule):
    """
    Adversarial thinking enhanced with RAG for threat detection.
    
    Uses retrieved knowledge to:
    - Reference known attack patterns
    - Identify manipulation techniques
    - Ground security analysis in documented threats
    """
    
    def __init__(
        self,
        knowledge_base_path: Optional[str] = None,
        llm_config: Optional[LLMThinkingConfig] = None
    ):
        config = llm_config or LLMThinkingConfig()
        config.system_prompt = """You are an Adversarial Thinking reasoning system enhanced with knowledge retrieval.

Your methodology:
1. ASSUME malicious intent - think like an attacker
2. IDENTIFY potential attack vectors and vulnerabilities
3. RETRIEVE known attack patterns and techniques
4. DETECT manipulation, deception, and social engineering
5. ASSESS threat levels and prioritize risks

Be paranoid but rational - not everything is an attack.
Consider both technical and social attack surfaces."""

        super().__init__(
            name="RAGAdversarialThinking",
            knowledge_base_path=knowledge_base_path,
            llm_config=config
        )
    
    def _initialize_parameters(self) -> Dict[str, float]:
        params = super()._initialize_parameters()
        params.update({
            "threat_sensitivity": 0.7,
            "false_positive_tolerance": 0.3,
            "attack_surface_coverage": 0.8,
        })
        return params
    
    async def reason_async(self) -> ThinkingOutput:
        """Perform RAG-enhanced adversarial thinking."""
        start_time = time.time()
        
        if not self._context_buffer:
            return ThinkingOutput(
                module_name=self.name,
                belief_updates={},
                contradictions=[],
                insights=["No situation to analyze for threats"],
                processing_time=0.0
            )
        
        full_context = "\n".join(self._context_buffer)
        
        analysis_prompt = f"""Analyze this for potential threats and adversarial patterns:

{full_context}

Perform adversarial analysis:

1. **Attack Surface**: What could be exploited?
2. **Threat Actors**: Who might have malicious intent?
3. **Attack Patterns**: What known attack techniques might apply?
4. **Manipulation Indicators**: Signs of deception or social engineering
5. **Vulnerabilities**: Weaknesses that could be exploited
6. **Risk Assessment**: Likelihood and impact of threats

Respond with JSON:
```json
{{
    "attack_surfaces": ["..."],
    "potential_threats": [
        {{"threat": "...", "likelihood": 0.0-1.0, "impact": "low/medium/high/critical"}}
    ],
    "manipulation_indicators": ["..."],
    "vulnerabilities": ["..."],
    "recommended_mitigations": ["..."],
    "overall_risk_level": "low/medium/high/critical",
    "beliefs": {{"claim": confidence}},
    "insights": ["..."]
}}
```"""

        analysis = await self._llm_reason_with_rag(analysis_prompt)
        
        belief_updates, contradictions, insights = self._parse_adversarial_analysis(analysis)
        
        return ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=contradictions,
            insights=insights,
            metadata={
                "methodology": "RAG-enhanced adversarial thinking",
                "analysis_type": "threat_detection",
            },
            processing_time=time.time() - start_time
        )
    
    def _parse_adversarial_analysis(self, analysis: str) -> tuple:
        """Parse adversarial analysis response."""
        import json
        import re
        
        belief_updates = {}
        contradictions = []
        insights = []
        
        try:
            json_match = re.search(r'```json\s*(.*?)\s*```', analysis, re.DOTALL)
            if json_match:
                parsed = json.loads(json_match.group(1))
                
                belief_updates = parsed.get("beliefs", {})
                insights = parsed.get("insights", [])
                
                # Add threats as beliefs
                for threat in parsed.get("potential_threats", []):
                    threat_name = threat.get("threat", "Unknown threat")
                    likelihood = threat.get("likelihood", 0.5)
                    impact = threat.get("impact", "medium")
                    
                    impact_multiplier = {"low": 0.7, "medium": 1.0, "high": 1.2, "critical": 1.5}
                    adjusted = min(1.0, likelihood * impact_multiplier.get(impact, 1.0))
                    
                    belief_updates[f"Threat: {threat_name}"] = adjusted
                
                # Add vulnerabilities
                for vuln in parsed.get("vulnerabilities", []):
                    insights.append(f"Vulnerability: {vuln}")
                
                # Add mitigations
                for mitigation in parsed.get("recommended_mitigations", []):
                    insights.append(f"Mitigation: {mitigation}")
                
                # Overall risk
                risk = parsed.get("overall_risk_level", "unknown")
                insights.insert(0, f"Overall risk level: {risk.upper()}")
        
        except (json.JSONDecodeError, AttributeError):
            insights = [analysis[:500]]
        
        return belief_updates, contradictions, insights
