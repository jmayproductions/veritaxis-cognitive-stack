"""
Integration Examples - How to integrate THINKING_MODULE into various systems
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from THINKING_MODULE import (
    create_thinking_mesh,
    quick_think,
    QuantumThinkingModule,
    CriticalThinkingModule,
    ThinkingModule,
    ThinkingOutput
)


# ============================================================================
# EXAMPLE 1: Integration with LLM/GPT Systems
# ============================================================================

def integrate_with_llm(llm_response: str, context: dict = None) -> dict:
    """
    Enhance LLM output with structured thinking analysis.
    
    This wraps LLM responses in a thinking mesh to add:
    - Belief confidence scores
    - Contradiction detection
    - Multi-perspective analysis
    - Evidence-based validation
    """
    # Create mesh with appropriate thinking types
    mesh = create_thinking_mesh("quantum", "critical", "probabilistic")
    
    # Add context if available
    if context:
        mesh.ingest_all(llm_response, context=context)
    else:
        mesh.ingest_all(llm_response)
    
    # Get enhanced analysis
    result = mesh.reason_mesh()
    
    return {
        "original_response": llm_response,
        "belief_scores": result.belief_updates,
        "confidence_range": (
            min(result.belief_updates.values()) if result.belief_updates else 0,
            max(result.belief_updates.values()) if result.belief_updates else 0
        ),
        "contradictions_found": len(result.contradictions),
        "contradictions": [c.to_dict() for c in result.contradictions],
        "enhanced_insights": result.insights,
        "metadata": result.metadata
    }


def example_llm_integration():
    """Demonstrate LLM integration."""
    print("=" * 80)
    print("INTEGRATION 1: LLM Enhancement")
    print("=" * 80)
    
    llm_output = """
    Based on the analysis, I believe that:
    1. AI will revolutionize healthcare within 5 years
    2. Current AI systems are not capable of general reasoning
    3. AI will achieve human-level intelligence soon
    """
    
    enhanced = integrate_with_llm(llm_output, context={
        "domain": "AI predictions",
        "requires_evidence": True
    })
    
    print(f"\n📝 Original LLM Response:")
    print(f"   {llm_output[:100]}...")
    
    print(f"\n📊 Enhanced Analysis:")
    print(f"   Confidence range: {enhanced['confidence_range'][0]:.2f} - {enhanced['confidence_range'][1]:.2f}")
    print(f"   Contradictions detected: {enhanced['contradictions_found']}")
    
    if enhanced['contradictions']:
        print(f"\n⚠️  Contradictions:")
        for contra in enhanced['contradictions'][:3]:
            print(f"   • {contra['explanation']}")
    
    print()


# ============================================================================
# EXAMPLE 2: Integration with Web API / Microservice
# ============================================================================

class ThinkingAPI:
    """RESTful API wrapper for thinking modules."""
    
    def __init__(self):
        self.meshes = {}
    
    def create_session(self, session_id: str, thinking_types: list) -> dict:
        """Create a thinking session."""
        mesh = create_thinking_mesh(*thinking_types)
        self.meshes[session_id] = mesh
        
        return {
            "session_id": session_id,
            "thinking_types": thinking_types,
            "status": "created"
        }
    
    def think(self, session_id: str, input_data: str, mode: str = "parallel") -> dict:
        """Process input through thinking mesh."""
        if session_id not in self.meshes:
            return {"error": "Session not found"}
        
        mesh = self.meshes[session_id]
        mesh.ingest_all(input_data)
        result = mesh.reason_mesh(execution_mode=mode)
        
        return {
            "session_id": session_id,
            "result": result.to_dict(),
            "stats": mesh.get_statistics()
        }
    
    def get_stats(self, session_id: str) -> dict:
        """Get session statistics."""
        if session_id not in self.meshes:
            return {"error": "Session not found"}
        
        return self.meshes[session_id].get_statistics()


def example_api_integration():
    """Demonstrate API integration."""
    print("=" * 80)
    print("INTEGRATION 2: Web API / Microservice")
    print("=" * 80)
    
    # Create API instance
    api = ThinkingAPI()
    
    # Create session
    session = api.create_session("user_123", ["quantum", "critical", "lateral"])
    print(f"\n✅ Session created: {session['session_id']}")
    print(f"   Thinking types: {', '.join(session['thinking_types'])}")
    
    # Process request
    response = api.think("user_123", "Evaluate the feasibility of Mars colonization")
    print(f"\n📊 API Response:")
    print(f"   Beliefs analyzed: {len(response['result']['belief_updates'])}")
    print(f"   Processing time: {response['result']['processing_time']:.4f}s")
    print(f"   Total executions: {response['stats']['total_executions']}")
    
    print()


# ============================================================================
# EXAMPLE 3: Integration with Data Analysis Pipeline
# ============================================================================

def analyze_dataset_with_thinking(data_insights: list) -> dict:
    """
    Integrate thinking module into data analysis pipeline.
    
    Use case: After statistical analysis, apply thinking modules to:
    - Identify contradictions in data findings
    - Generate alternative hypotheses
    - Assess causal relationships
    """
    # Use systems thinking for interconnected data analysis
    systems = SystemsThinkingModule()
    
    # Convert insights to system elements
    elements = [insight['finding'] for insight in data_insights]
    connections = []
    
    # Create connections based on correlations
    for i, insight_a in enumerate(data_insights):
        for insight_b in data_insights[i+1:]:
            if 'correlation' in insight_a and 'correlation' in insight_b:
                connections.append({
                    "from": insight_a['finding'],
                    "to": insight_b['finding'],
                    "strength": abs(insight_a.get('correlation', 0))
                })
    
    systems.ingest({
        "elements": elements,
        "connections": connections
    })
    
    result = systems.reason()
    
    return {
        "original_insights": data_insights,
        "systems_analysis": result.to_dict(),
        "leverage_points": result.metadata.get('leverage_points', []),
        "feedback_loops": result.metadata.get('feedback_loops', 0)
    }


def example_data_pipeline_integration():
    """Demonstrate data pipeline integration."""
    print("=" * 80)
    print("INTEGRATION 3: Data Analysis Pipeline")
    print("=" * 80)
    
    # Simulated data insights
    data_insights = [
        {"finding": "User engagement increases with feature A", "correlation": 0.7},
        {"finding": "Revenue correlates with user engagement", "correlation": 0.8},
        {"finding": "Feature A usage decreases over time", "correlation": -0.5},
    ]
    
    analysis = analyze_dataset_with_thinking(data_insights)
    
    print(f"\n📈 Data Insights: {len(analysis['original_insights'])}")
    print(f"\n🌐 Systems Analysis:")
    print(f"   Feedback loops detected: {analysis['feedback_loops']}")
    print(f"   Leverage points: {len(analysis['leverage_points'])}")
    
    print(f"\n💡 Key Insights:")
    for insight in analysis['systems_analysis']['insights'][:5]:
        print(f"   {insight}")
    
    print()


# ============================================================================
# EXAMPLE 4: Custom Thinking Module for Domain-Specific Reasoning
# ============================================================================

class FinancialRiskThinkingModule(ThinkingModule):
    """
    Custom thinking module for financial risk assessment.
    
    Combines elements of probabilistic and critical thinking
    specialized for financial domain.
    """
    
    def _initialize_parameters(self):
        return {
            "risk_aversion": 0.7,
            "volatility_weight": 0.6,
            "diversification_bonus": 0.3,
            "liquidity_requirement": 0.5
        }
    
    def ingest(self, input_data, context=None):
        """Ingest financial data."""
        if isinstance(input_data, dict) and "assets" in input_data:
            for asset in input_data["assets"]:
                risk_score = asset.get("risk", 0.5)
                return_potential = asset.get("return", 0.5)
                
                # Calculate risk-adjusted return
                adjusted = return_potential * (1 - risk_score * self.parameters["risk_aversion"])
                
                self.update_belief(
                    asset["name"],
                    adjusted,
                    evidence=[f"Risk: {risk_score}", f"Return: {return_potential}"]
                )
    
    def reason(self):
        """Perform financial risk reasoning."""
        import time
        start_time = time.time()
        
        belief_updates = {}
        insights = ["🏦 Initiating financial risk assessment..."]
        
        # Calculate portfolio risk
        total_risk = 0
        for claim, belief in self.beliefs.items():
            belief_updates[claim] = belief.confidence
            total_risk += (1 - belief.confidence)
        
        avg_risk = total_risk / len(self.beliefs) if self.beliefs else 0
        
        insights.append(f"Portfolio average risk: {avg_risk:.2f}")
        
        # Check diversification
        if len(self.beliefs) < 5:
            insights.append("⚠️  Warning: Low diversification - consider more assets")
        else:
            insights.append("✓ Good diversification")
        
        processing_time = time.time() - start_time
        
        return ThinkingOutput(
            module_name=self.name,
            belief_updates=belief_updates,
            contradictions=[],
            insights=insights,
            metadata={"portfolio_risk": avg_risk},
            processing_time=processing_time
        )


def example_custom_domain_module():
    """Demonstrate custom domain-specific module."""
    print("=" * 80)
    print("INTEGRATION 4: Custom Domain Module (Financial Risk)")
    print("=" * 80)
    
    # Create custom module
    fin_risk = FinancialRiskThinkingModule(name="FinancialRisk")
    
    # Ingest financial data
    portfolio = {
        "assets": [
            {"name": "Tech Stock A", "risk": 0.7, "return": 0.8},
            {"name": "Bond Fund B", "risk": 0.2, "return": 0.4},
            {"name": "Real Estate C", "risk": 0.5, "return": 0.6},
            {"name": "Index Fund D", "risk": 0.3, "return": 0.5},
        ]
    }
    
    fin_risk.ingest(portfolio)
    result = fin_risk.reason()
    
    print(f"\n📊 Risk Assessment Results:")
    for asset, score in result.belief_updates.items():
        print(f"   {asset}: Risk-adjusted score = {score:.3f}")
    
    print(f"\n💡 Insights:")
    for insight in result.insights:
        print(f"   {insight}")
    
    print(f"\n📈 Portfolio Risk: {result.metadata['portfolio_risk']:.3f}")
    
    print()


# ============================================================================
# EXAMPLE 5: Integration with AI Agent System
# ============================================================================

class AIAgent:
    """AI agent with integrated thinking capabilities."""
    
    def __init__(self, agent_id: str, thinking_types: list):
        self.agent_id = agent_id
        self.mesh = create_thinking_mesh(*thinking_types)
        self.memory = []
    
    def perceive(self, observation: str):
        """Process observation."""
        self.memory.append({"type": "observation", "content": observation})
        self.mesh.ingest_all(observation)
    
    def think(self) -> dict:
        """Think about current state."""
        result = self.mesh.reason_mesh()
        
        self.memory.append({
            "type": "thought",
            "beliefs": result.belief_updates,
            "insights": result.insights
        })
        
        return result.to_dict()
    
    def decide(self, options: list) -> str:
        """Make decision based on beliefs."""
        # Get current beliefs
        result = self.mesh.reason_mesh()
        
        # Score each option
        scores = {}
        for option in options:
            # Simple scoring: match option against beliefs
            score = 0
            for belief, confidence in result.belief_updates.items():
                if any(word in belief.lower() for word in option.lower().split()):
                    score += confidence
            scores[option] = score
        
        # Return best option
        best_option = max(scores.items(), key=lambda x: x[1])
        
        self.memory.append({
            "type": "decision",
            "options": options,
            "chosen": best_option[0],
            "score": best_option[1]
        })
        
        return best_option[0]


def example_agent_integration():
    """Demonstrate AI agent integration."""
    print("=" * 80)
    print("INTEGRATION 5: AI Agent System")
    print("=" * 80)
    
    # Create agent with thinking capabilities
    agent = AIAgent("agent_001", ["quantum", "critical", "systems"])
    
    # Agent perceives environment
    agent.perceive("The market is volatile. Multiple factors suggest instability.")
    agent.perceive("However, long-term trends remain positive.")
    
    # Agent thinks
    thoughts = agent.think()
    print(f"\n🤖 Agent {agent.agent_id} Thinking:")
    print(f"   Beliefs formed: {len(thoughts['belief_updates'])}")
    print(f"   Contradictions detected: {len(thoughts['contradictions'])}")
    
    # Agent decides
    options = ["Invest aggressively", "Hold position", "Reduce exposure"]
    decision = agent.decide(options)
    
    print(f"\n🎯 Decision: {decision}")
    print(f"\n📝 Memory entries: {len(agent.memory)}")
    
    print()


# ============================================================================
# MAIN - Run All Integration Examples
# ============================================================================

if __name__ == "__main__":
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "THINKING MODULE - INTEGRATION EXAMPLES" + " " * 19 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    example_llm_integration()
    example_api_integration()
    example_data_pipeline_integration()
    example_custom_domain_module()
    example_agent_integration()
    
    print("=" * 80)
    print("✅ All integration examples completed successfully!")
    print("=" * 80)
    print()
    print("💡 These examples demonstrate how to integrate THINKING_MODULE into:")
    print("   • LLM/GPT systems for enhanced reasoning")
    print("   • Web APIs and microservices")
    print("   • Data analysis pipelines")
    print("   • Custom domain-specific applications")
    print("   • AI agent architectures")
    print()
