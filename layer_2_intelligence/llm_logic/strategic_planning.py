"""
Strategic Planning & System Design Module - Build vs Buy, System Focus, Team Structure

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- No GPUs before PMF (Product-Market Fit)
- Training from scratch (almost) never makes sense
- Focus on system, not just the model
- Build LLMOps for faster iteration (not YAML files)
- Don't build LLM features you can buy (text-to-SQL, doc chatbots)
- AI in the loop; humans at the center (Centaur paradigm)
- Team progression: AI Engineer → MLE (when needed)
- Shortening feedback cycles (DevOps → MLOps → LLMOps)
- Production monitoring + continual improvement linked by evaluation

Key insights:
- $6B Series A spent on training without clear product vision (mistake!)
- Pretraining from scratch impractical for most organizations
- Most successful businesses are NOT LLM businesses
- LLMs as tools to accelerate workflows (GitHub Copilot model)
- Human-computer centaur > full automation
- Build custom only when it's your core competitive advantage
- Phase 1-2: AI Engineer, Phase 3: MLE (if needed)
- Iteration speed > reproducible workflows
- Production monitoring → evaluation → improvement loop
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from enum import Enum

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config: Optional[Dict[str, Any]] = None):
            self.config = config or {}


class ProjectPhase(Enum):
    """Project maturity phases"""
    DEMO = "demo"  # Proof of concept
    MVP = "mvp"  # Minimum viable product
    PRE_PMF = "pre_pmf"  # Before product-market fit
    POST_PMF = "post_pmf"  # After product-market fit
    SCALE = "scale"  # Scaling production


class BuildDecision(Enum):
    """Build vs buy decision"""
    BUY = "buy"  # Use existing API/tool
    BUILD = "build"  # Build custom solution
    WAIT = "wait"  # Not ready yet


class TeamRole(Enum):
    """Team roles for LLM projects"""
    AI_ENGINEER = "ai_engineer"  # Prompting, evals, data
    MLE = "mle"  # Modeling, optimization, debugging
    DOMAIN_EXPERT = "domain_expert"  # Product vision
    NONE_YET = "none_yet"  # Too early


class StrategicPlanningModule(BaseModule):
    """
    Strategic planning and system design for LLM applications
    
    Implements production-proven decision frameworks
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.config = config or {}
        
        # Project state
        self._project_phase = ProjectPhase.DEMO
        self._has_pmf = False
        self._team_composition = []
        
        # Decision history
        self._build_decisions = []
        self._iteration_metrics = []
        
        # Configuration
        self.pmf_threshold = self.config.get('pmf_threshold', 0.40)  # 40% users "very disappointed"
        self.cost_threshold_per_query = self.config.get('cost_threshold', 0.01)  # $0.01 per query
        
        # Metrics
        self._metrics = {
            'decisions_made': 0,
            'builds_avoided': 0,
            'iteration_time_days': 7,  # Days per iteration
            'feedback_cycle_time_hours': 24
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for strategic decisions"""
        return {
            "type": "object",
            "properties": {
                "decision": {"type": "string"},
                "reasoning": {"type": "string"},
                "recommendation": {"type": "string"},
                "phase": {"type": "string"}
            }
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute strategic planning (required by BaseModule)
        
        Args:
            input_data: Dict with command and parameters
        
        Returns:
            Planning decision
        """
        command = input_data.get('command', 'build_or_buy')
        
        if command == 'build_or_buy':
            return self.should_build_or_buy(
                input_data.get('feature', ''),
                input_data.get('context', {})
            )
        elif command == 'check_pmf':
            return self.check_product_market_fit(
                input_data.get('user_retention', 0.0),
                input_data.get('would_be_disappointed', 0.0)
            )
        elif command == 'team_hiring':
            return self.recommend_team_hire(
                input_data.get('current_phase', 'demo')
            )
        else:
            return {'error': f'Unknown command: {command}'}
    
    def should_build_or_buy(self, 
                           feature: str,
                           context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Decide whether to build custom or buy/use existing
        
        Pattern: Don't build what you can buy (text-to-SQL, doc chatbots)
        
        Args:
            feature: Feature description
            context: Project context
        
        Returns:
            Build vs buy recommendation
        """
        # Common features that should be bought
        buy_features = {
            'text-to-sql': 'General problem, many vendors (Defog, Seek, etc.)',
            'documentation chatbot': 'Commodity feature, use existing solutions',
            'knowledge base chat': 'General problem, buy from vendors',
            'customer support chat': 'Complex domain, existing solutions better',
            'code generation': 'Use GitHub Copilot or similar',
            'translation': 'Use existing APIs (Google, DeepL)',
            'summarization': 'Generic capability, use Claude/GPT'
        }
        
        feature_lower = feature.lower()
        
        # Check if it's a buy feature
        for buy_feature, reason in buy_features.items():
            if buy_feature in feature_lower:
                self._metrics['builds_avoided'] += 1
                return {
                    'decision': BuildDecision.BUY.value,
                    'feature': feature,
                    'reasoning': reason,
                    'recommendation': 'Focus R&D on core competitive advantages',
                    'note': 'These are hellos-world of LLM apps - waste of R&D resources',
                    'phase': self._project_phase.value
                }
        
        # Check if core to business
        is_core = context.get('is_core_business', False)
        has_unique_data = context.get('has_unique_data', False)
        high_volume = context.get('query_volume', 0) > 1_000_000  # 1M+ queries/month
        
        # Decision logic
        if not self._has_pmf:
            decision = BuildDecision.WAIT
            reasoning = "No GPUs before PMF - focus on product-market fit first"
        elif is_core and has_unique_data and high_volume:
            decision = BuildDecision.BUILD
            reasoning = "Core business + unique data + high volume = competitive advantage"
        elif is_core and has_unique_data:
            decision = BuildDecision.BUILD
            reasoning = "Core business with unique data justifies custom solution"
        else:
            decision = BuildDecision.BUY
            reasoning = "Not core or lacks unique data - use existing solutions"
        
        self._metrics['decisions_made'] += 1
        
        # Record decision
        self._build_decisions.append({
            'timestamp': datetime.now().isoformat(),
            'feature': feature,
            'decision': decision.value,
            'reasoning': reasoning
        })
        
        return {
            'decision': decision.value,
            'feature': feature,
            'reasoning': reasoning,
            'is_core': is_core,
            'has_unique_data': has_unique_data,
            'recommendation': self._generate_build_recommendation(decision, context),
            'phase': self._project_phase.value
        }
    
    def _generate_build_recommendation(self, 
                                      decision: BuildDecision,
                                      context: Dict[str, Any]) -> str:
        """Generate detailed recommendation"""
        if decision == BuildDecision.BUY:
            return "Use existing APIs/vendors. Focus engineering on unique value proposition."
        elif decision == BuildDecision.BUILD:
            if not context.get('has_evals', False):
                return "Build evals first, then iterate on custom solution"
            return "Build custom solution, but start with prompting before fine-tuning"
        else:  # WAIT
            return "Achieve PMF first. Use existing APIs for now."
    
    def check_product_market_fit(self,
                                user_retention: float,
                                would_be_disappointed: float) -> Dict[str, Any]:
        """
        Check if product has achieved PMF
        
        Pattern: No GPUs before PMF
        
        Args:
            user_retention: Monthly retention rate
            would_be_disappointed: % users "very disappointed" if product went away
        
        Returns:
            PMF assessment
        """
        # Sean Ellis test: >40% "very disappointed" = PMF
        has_pmf = would_be_disappointed >= self.pmf_threshold
        
        old_pmf = self._has_pmf
        self._has_pmf = has_pmf
        
        if has_pmf and not old_pmf:
            self._project_phase = ProjectPhase.POST_PMF
        
        return {
            'has_pmf': has_pmf,
            'would_be_disappointed': would_be_disappointed,
            'threshold': self.pmf_threshold,
            'user_retention': user_retention,
            'phase': self._project_phase.value,
            'recommendation': self._generate_pmf_recommendation(has_pmf),
            'note': 'Sean Ellis test: >40% very disappointed = PMF'
        }
    
    def _generate_pmf_recommendation(self, has_pmf: bool) -> str:
        """Generate PMF-based recommendation"""
        if has_pmf:
            return "PMF achieved! Now consider: scaling, optimization, custom models if needed"
        else:
            return "Focus on PMF. Use existing APIs. No GPUs, no custom training, no fine-tuning yet."
    
    def should_train_from_scratch(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Decide if training from scratch makes sense
        
        Pattern: Training from scratch (almost) never makes sense
        
        Args:
            context: Project context
        
        Returns:
            Training recommendation
        """
        # Almost never train from scratch
        is_foundation_model_company = context.get('is_foundation_model_company', False)
        has_billions_in_funding = context.get('funding_millions', 0) >= 1000  # $1B+
        
        should_train = is_foundation_model_company and has_billions_in_funding
        
        return {
            'should_train_from_scratch': should_train,
            'reasoning': self._get_training_reasoning(should_train, context),
            'alternative': 'Use existing models (GPT-4, Claude) via API',
            'note': 'For MOST organizations, pretraining from scratch is impractical distraction',
            'better_focus': 'Build great system around model, not train model itself'
        }
    
    def _get_training_reasoning(self, should_train: bool, context: Dict[str, Any]) -> str:
        """Get reasoning for training decision"""
        if should_train:
            return "Foundation model company with massive funding - training makes sense"
        
        reasons = []
        if not context.get('has_pmf', False):
            reasons.append("No PMF yet")
        if context.get('funding_millions', 0) < 1000:
            reasons.append("Insufficient funding (<$1B)")
        if not context.get('is_foundation_model_company', False):
            reasons.append("Not a foundation model company")
        
        return "Don't train: " + ", ".join(reasons)
    
    def recommend_team_hire(self, current_phase: str) -> Dict[str, Any]:
        """
        Recommend team hiring based on project phase
        
        Pattern: AI Engineer (Phase 1-2) → MLE (Phase 3+)
        
        Args:
            current_phase: Current project phase
        
        Returns:
            Hiring recommendation
        """
        phase = ProjectPhase(current_phase)
        
        recommendations = {
            ProjectPhase.DEMO: {
                'hire': TeamRole.DOMAIN_EXPERT,
                'reasoning': 'Need product vision before engineering',
                'skills': ['Product strategy', 'User research', 'Domain expertise']
            },
            ProjectPhase.MVP: {
                'hire': TeamRole.AI_ENGINEER,
                'reasoning': 'Need prompt engineering, evals, data collection',
                'skills': ['Prompting', 'Evaluation design', 'Data collection', 'API integration']
            },
            ProjectPhase.PRE_PMF: {
                'hire': TeamRole.AI_ENGINEER,
                'reasoning': 'Focus on iteration speed and user feedback',
                'skills': ['Fast iteration', 'A/B testing', 'User feedback loops']
            },
            ProjectPhase.POST_PMF: {
                'hire': TeamRole.MLE,
                'reasoning': 'Now optimize: fine-tuning, RAG, model selection, debugging',
                'skills': ['Fine-tuning', 'RAG optimization', 'Model debugging', 'Performance tuning']
            },
            ProjectPhase.SCALE: {
                'hire': TeamRole.MLE,
                'reasoning': 'Need infrastructure, optimization, cost reduction',
                'skills': ['Infrastructure', 'Cost optimization', 'Latency reduction', 'Model compression']
            }
        }
        
        rec = recommendations[phase]
        
        return {
            'phase': phase.value,
            'recommended_hire': rec['hire'].value,
            'reasoning': rec['reasoning'],
            'required_skills': rec['skills'],
            'warning': 'Hiring MLE too early is waste of time and money',
            'note': 'Check in with MLE during Phase 1-2, but dont hire full-time yet',
            'domain_expert': 'Always need domain expert (founding team or PM)'
        }
    
    def evaluate_system_vs_model_focus(self, 
                                      investment_split: Dict[str, float]) -> Dict[str, Any]:
        """
        Evaluate system vs model investment split
        
        Pattern: Focus on system, not just the model
        
        Args:
            investment_split: Dict with 'system' and 'model' percentages
        
        Returns:
            Investment recommendation
        """
        system_pct = investment_split.get('system', 0.0)
        model_pct = investment_split.get('model', 0.0)
        
        # Recommended: 80% system, 20% model (roughly)
        recommended_system = 0.80
        recommended_model = 0.20
        
        is_balanced = system_pct >= 0.70  # At least 70% on system
        
        return {
            'is_balanced': is_balanced,
            'current_split': investment_split,
            'recommended_split': {
                'system': recommended_system,
                'model': recommended_model
            },
            'system_components': [
                'Data collection and quality',
                'Evaluation and testing',
                'Production monitoring',
                'User feedback loops',
                'RAG and context',
                'Guardrails and safety',
                'Workflow optimization',
                'Human-in-the-loop'
            ],
            'recommendation': self._get_investment_recommendation(system_pct),
            'note': 'Great products are more than thin wrapper around API - but system matters more than model'
        }
    
    def _get_investment_recommendation(self, system_pct: float) -> str:
        """Get investment recommendation"""
        if system_pct >= 0.80:
            return "Excellent balance - investing heavily in system"
        elif system_pct >= 0.70:
            return "Good balance - system is priority"
        elif system_pct >= 0.50:
            return "Warning: Too much focus on model, not enough on system"
        else:
            return "Critical: Overinvesting in model. System is what creates competitive moat!"
    
    def assess_llmops_maturity(self, current_capabilities: Dict[str, bool]) -> Dict[str, Any]:
        """
        Assess LLMOps maturity
        
        Pattern: Build LLMOps for faster iteration, not YAML files
        
        Args:
            current_capabilities: Dict of capability flags
        
        Returns:
            Maturity assessment
        """
        # Core LLMOps capabilities (not just YAML!)
        core_capabilities = {
            'production_monitoring': 'Collecting production data',
            'evaluation_pipeline': 'Evaluating outputs',
            'continual_improvement': 'Feeding back to development',
            'fast_iteration': 'Shortened feedback cycles',
            'data_collection': 'Systematic data capture'
        }
        
        # Nice-to-have (but not core)
        nice_to_have = {
            'reproducible_experiments': 'Experiment tracking',
            'prompt_versioning': 'Prompt management',
            'yaml_configs': 'Config management'
        }
        
        # Check maturity
        core_count = sum(1 for cap in core_capabilities if current_capabilities.get(cap, False))
        nice_count = sum(1 for cap in nice_to_have if current_capabilities.get(cap, False))
        
        maturity_pct = core_count / len(core_capabilities)
        
        if maturity_pct >= 0.80:
            maturity = "Advanced"
        elif maturity_pct >= 0.60:
            maturity = "Intermediate"
        elif maturity_pct >= 0.40:
            maturity = "Basic"
        else:
            maturity = "Nascent"
        
        return {
            'maturity_level': maturity,
            'maturity_percentage': maturity_pct,
            'core_capabilities_met': core_count,
            'core_capabilities_total': len(core_capabilities),
            'missing_core': [cap for cap in core_capabilities if not current_capabilities.get(cap, False)],
            'recommendation': self._get_llmops_recommendation(maturity_pct),
            'focus': 'Shorten feedback cycles (work → outcomes), not YAML files!',
            'roots': 'DevOps → Lean Startup → Lean Manufacturing → Toyota Production System',
            'tools': ['LangSmith', 'Log10', 'LangFuse', 'W&B Weave', 'HoneyHive']
        }
    
    def _get_llmops_recommendation(self, maturity_pct: float) -> str:
        """Get LLMOps recommendation"""
        if maturity_pct >= 0.80:
            return "Strong LLMOps - keep iterating and improving"
        elif maturity_pct >= 0.60:
            return "Good foundation - focus on closing feedback loops"
        elif maturity_pct >= 0.40:
            return "Build production monitoring and evaluation pipeline"
        else:
            return "Start with: 1) Production logging, 2) Evaluation, 3) Improvement feedback loop"
    
    def assess_human_ai_integration(self, 
                                   automation_level: float,
                                   user_happiness: float) -> Dict[str, Any]:
        """
        Assess human-AI integration
        
        Pattern: AI in the loop; humans at the center (Centaur paradigm)
        
        Args:
            automation_level: 0.0 = all human, 1.0 = all AI
            user_happiness: User satisfaction score (0.0-1.0)
        
        Returns:
            Integration assessment
        """
        # Optimal: 0.3-0.7 automation (AI as tool, human in control)
        is_optimal = 0.3 <= automation_level <= 0.7
        
        paradigm = self._determine_paradigm(automation_level)
        
        return {
            'automation_level': automation_level,
            'paradigm': paradigm,
            'is_optimal': is_optimal,
            'user_happiness': user_happiness,
            'recommendation': self._get_integration_recommendation(automation_level, paradigm),
            'optimal_range': [0.3, 0.7],
            'model': 'GitHub Copilot (human-computer centaur)',
            'note': 'LLMs brittle today - best as tools to accelerate workflows, not replace them',
            'benefits': [
                'More confident',
                'Easier coding',
                'More error-free',
                'More readable code',
                'Increased productivity'
            ]
        }
    
    def _determine_paradigm(self, automation_level: float) -> str:
        """Determine human-AI paradigm"""
        if automation_level < 0.2:
            return "Human-dominant (AI as suggestion)"
        elif automation_level < 0.4:
            return "Human-centered (AI as tool)"
        elif automation_level < 0.7:
            return "Centaur (balanced collaboration)"
        elif automation_level < 0.9:
            return "AI-dominant (human oversight)"
        else:
            return "Full automation (risky!)"
    
    def _get_integration_recommendation(self, automation_level: float, paradigm: str) -> str:
        """Get integration recommendation"""
        if automation_level > 0.7:
            return "Too much automation! Risky and brittle. Put humans in control."
        elif automation_level < 0.3:
            return "Underutilizing AI. Consider more AI acceleration of workflows."
        else:
            return f"Good balance - {paradigm}. Keep humans at center, AI as productivity tool."
    
    def get_strategic_metrics(self) -> Dict[str, Any]:
        """Get strategic planning metrics"""
        return {
            'decisions_made': self._metrics['decisions_made'],
            'builds_avoided': self._metrics['builds_avoided'],
            'has_pmf': self._has_pmf,
            'current_phase': self._project_phase.value,
            'iteration_time_days': self._metrics['iteration_time_days'],
            'feedback_cycle_hours': self._metrics['feedback_cycle_time_hours'],
            'build_decisions': len(self._build_decisions),
            'core_principles': [
                'No GPUs before PMF',
                'Training from scratch (almost) never',
                'Focus on system, not model',
                'Build LLMOps for iteration speed',
                'Dont build what you can buy',
                'AI in loop; humans at center',
                'Hire AI Engineer first, MLE later'
            ]
        }
