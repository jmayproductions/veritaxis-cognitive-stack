"""
Cost Optimization & Future Planning Module - Decreasing costs, economic feasibility

Based on production patterns from "What We Learned from a Year of Building with LLMs":
- Cost of cognition decreasing exponentially (Moore's Law for AI)
- Infeasible today → premium feature (years) → commodity (shortly after)
- Demo to production gap (35 years for self-driving: 1988 → 2023)
- Year 1 of N for LLM applications (we're just getting started)
- Economic feasibility calculations for when apps become viable
- Build systems and organizations with exponential cost decrease in mind
- 0 to 1 demos are fun, but it's time for 1 to N products
- Rigorous engineering, testing, refinement over magic demos

Key insights:
- Self-driving: Neural net (1988) → Waymo demo (2013) → Permit (2023) = 35 years!
- First car driven by neural network: 1988 (ALVINN project)
- What's infeasible today will be premium feature in few years
- Cost trends make previously impossible applications economically viable
- Need to bridge demo → production gap with rigorous engineering
- Strategic fact: build knowing costs will plummet
- Year 1 complete, many years ahead for LLM applications

Integration: Uses real cost data from cost_tracker for analysis
"""

import json
import math
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    try:
        from ..base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            pass

try:
    from .cost_tracker import CostTracker, BudgetPeriod
except ImportError:
    CostTracker = None
    BudgetPeriod = None

logger = logging.getLogger(__name__)


class MaturityStage(Enum):
    """Application maturity stages"""
    INFEASIBLE = "infeasible"  # Too expensive/unreliable
    RESEARCH = "research"  # Research papers
    DEMO = "demo"  # Floor demo
    PREMIUM = "premium"  # Premium feature
    COMMODITY = "commodity"  # Commodity feature
    UBIQUITOUS = "ubiquitous"  # Everywhere


class CostTrend(Enum):
    """Cost trend direction"""
    DECREASING = "decreasing"  # Costs falling
    STABLE = "stable"  # Costs steady
    INCREASING = "increasing"  # Costs rising


class CostOptimizationModule(BaseModule):
    """
    Cost optimization and future planning for LLM applications
    
    Implements production-proven cost modeling and forecasting
    """
    
    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        cost_tracker: Optional[CostTracker] = None
    ):
        super().__init__(config)
        self.config = config or {}
        self.cost_tracker = cost_tracker
        
        # Cost history
        self._cost_history = []
        self._feasibility_projections = []
        
        # Configuration
        self.annual_cost_reduction = self.config.get('annual_cost_reduction', 0.50)  # 50% per year
        self.feasibility_threshold = self.config.get('feasibility_threshold', 0.01)  # $0.01 per query
        
        # Metrics
        self._metrics = {
            'current_cost_per_query': 0.10,  # Start at $0.10
            'years_to_feasibility': 0,
            'cost_trend': CostTrend.DECREASING.value,
            'maturity_stage': MaturityStage.DEMO.value
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return schema for cost optimization results"""
        return {
            "type": "object",
            "properties": {
                "is_feasible": {"type": "boolean"},
                "current_cost": {"type": "number"},
                "years_to_feasibility": {"type": "number"},
                "recommendation": {"type": "string"}
            }
        }
    
    def get_real_cost_data(self, days: int = 7) -> Dict[str, Any]:
        """
        Get real cost data from cost_tracker
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dict with average costs and trends
        """
        if not self.cost_tracker:
            return {
                'has_data': False,
                'message': 'No cost tracker connected'
            }
        
        # Get recent cost data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get cost report from tracker
        report = self.cost_tracker.get_cost_report(
            start_date=start_date,
            end_date=end_date
        )
        
        # Calculate average cost per query
        total_cost = report.get('total_cost', 0)
        total_queries = report.get('total_queries', 0)
        
        avg_cost_per_query = total_cost / total_queries if total_queries > 0 else 0
        
        # Get cost by model
        model_costs = report.get('by_model', {})
        
        return {
            'has_data': True,
            'days_analyzed': days,
            'total_cost': total_cost,
            'total_queries': total_queries,
            'avg_cost_per_query': avg_cost_per_query,
            'model_breakdown': model_costs,
            'period_start': start_date.isoformat(),
            'period_end': end_date.isoformat()
        }
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute cost optimization (required by BaseModule)
        
        Args:
            input_data: Dict with command and parameters
        
        Returns:
            Cost analysis result
        """
        command = input_data.get('command', 'check_feasibility')
        
        if command == 'check_feasibility':
            return self.check_economic_feasibility(
                input_data.get('current_cost', 0.10),
                input_data.get('target_cost', 0.01)
            )
        elif command == 'project_costs':
            return self.project_future_costs(
                input_data.get('current_cost', 0.10),
                input_data.get('years', 5)
            )
        elif command == 'demo_to_production':
            return self.estimate_demo_to_production_time(
                input_data.get('domain', 'general')
            )
        else:
            return {'error': f'Unknown command: {command}'}
    
    def check_economic_feasibility(self,
                                   current_cost_per_query: Optional[float] = None,
                                   target_cost_per_query: float = 0.01) -> Dict[str, Any]:
        """
        Check if application is economically feasible
        
        Pattern: Calculate when costs decrease enough to make app viable
        Uses real cost data from cost_tracker if available
        
        Args:
            current_cost_per_query: Current cost per query (None = use real data)
            target_cost_per_query: Target cost for viability
        
        Returns:
            Feasibility analysis
        """
        # Try to get real cost data if not provided
        if current_cost_per_query is None:
            if self.cost_tracker:
                real_data = self.get_real_cost_data(days=7)
                if real_data['has_data'] and real_data['total_queries'] > 0:
                    current_cost_per_query = real_data['avg_cost_per_query']
                else:
                    current_cost_per_query = 0.10  # Default
            else:
                current_cost_per_query = 0.10  # Default
        
        is_feasible = current_cost_per_query <= target_cost_per_query
        
        if is_feasible:
            years_to_feasibility = 0
            maturity = MaturityStage.PREMIUM
        else:
            # Calculate years assuming exponential cost decrease
            # cost(t) = cost(0) * (1 - reduction_rate)^t
            # Solve for t when cost(t) = target
            reduction_rate = self.annual_cost_reduction
            years_to_feasibility = math.log(target_cost_per_query / current_cost_per_query) / math.log(1 - reduction_rate)
            
            if years_to_feasibility < 2:
                maturity = MaturityStage.DEMO
            elif years_to_feasibility < 5:
                maturity = MaturityStage.RESEARCH
            else:
                maturity = MaturityStage.INFEASIBLE
        
        self._metrics['current_cost_per_query'] = current_cost_per_query
        self._metrics['years_to_feasibility'] = years_to_feasibility
        self._metrics['maturity_stage'] = maturity.value
        
        return {
            'is_feasible': is_feasible,
            'current_cost_per_query': current_cost_per_query,
            'target_cost_per_query': target_cost_per_query,
            'years_to_feasibility': round(years_to_feasibility, 1),
            'maturity_stage': maturity.value,
            'recommendation': self._get_feasibility_recommendation(is_feasible, years_to_feasibility),
            'cost_reduction_rate': f"{self.annual_cost_reduction:.0%} per year",
            'note': 'Infeasible today -> premium feature (years) -> commodity (shortly after)'
        }
    
    def _get_feasibility_recommendation(self, is_feasible: bool, years: float) -> str:
        """Get feasibility recommendation"""
        if is_feasible:
            return "Economically feasible NOW - build and ship!"
        elif years < 1:
            return "Feasible within 1 year - start building demo now"
        elif years < 2:
            return "Feasible in ~2 years - build prototype, prepare for launch"
        elif years < 5:
            return "Feasible in 3-5 years - research phase, monitor costs"
        else:
            return f"Not feasible for {years:.0f}+ years - wait or find different approach"
    
    def project_future_costs(self,
                            current_cost: float,
                            years: int = 5) -> Dict[str, Any]:
        """
        Project future costs based on exponential decrease
        
        Pattern: Build systems knowing costs will plummet
        
        Args:
            current_cost: Current cost per query
            years: Years to project
        
        Returns:
            Cost projections
        """
        projections = []
        reduction_rate = self.annual_cost_reduction
        
        for year in range(years + 1):
            cost = current_cost * ((1 - reduction_rate) ** year)
            reduction_pct = (1 - cost / current_cost) * 100 if year > 0 else 0
            
            projections.append({
                'year': year,
                'cost_per_query': round(cost, 4),
                'cost_reduction_from_today': f"{reduction_pct:.0f}%",
                'maturity_stage': self._estimate_maturity_at_cost(cost)
            })
        
        self._feasibility_projections = projections
        
        return {
            'current_cost': current_cost,
            'reduction_rate': f"{reduction_rate:.0%} per year",
            'projections': projections,
            'year_5_cost': projections[-1]['cost_per_query'],
            'year_5_reduction': projections[-1]['cost_reduction_from_today'],
            'strategic_insight': 'Build systems and organizations with exponential cost decrease in mind',
            'moore_law_analogy': 'Like Moore Law for AI - costs halving regularly'
        }
    
    def _estimate_maturity_at_cost(self, cost: float) -> str:
        """Estimate maturity stage at given cost"""
        if cost > 1.0:
            return MaturityStage.INFEASIBLE.value
        elif cost > 0.10:
            return MaturityStage.RESEARCH.value
        elif cost > 0.01:
            return MaturityStage.DEMO.value
        elif cost > 0.001:
            return MaturityStage.PREMIUM.value
        else:
            return MaturityStage.COMMODITY.value
    
    def estimate_demo_to_production_time(self, domain: str) -> Dict[str, Any]:
        """
        Estimate time from demo to production
        
        Pattern: Self-driving took 35 years (1988 → 2023)
        
        Args:
            domain: Application domain
        
        Returns:
            Timeline estimate
        """
        # Domain complexity factors
        domain_timelines = {
            'self-driving': {
                'years': 35,
                'milestones': [
                    {'year': 1988, 'event': 'ALVINN: First neural network driven car'},
                    {'year': 2013, 'event': 'Waymo: First demo ride'},
                    {'year': 2023, 'event': 'Waymo: Driverless permit'},
                ],
                'factors': ['Safety critical', 'Regulatory', 'Hardware', 'Real-world complexity']
            },
            'chatbot': {
                'years': 3,
                'milestones': [
                    {'year': 2021, 'event': 'Research demos'},
                    {'year': 2023, 'event': 'ChatGPT launch'},
                    {'year': 2024, 'event': 'Production deployments'},
                ],
                'factors': ['Software only', 'Rapid iteration', 'Lower risk']
            },
            'code_assistant': {
                'years': 2,
                'milestones': [
                    {'year': 2021, 'event': 'GitHub Copilot beta'},
                    {'year': 2022, 'event': 'General availability'},
                    {'year': 2023, 'event': 'Widespread adoption'},
                ],
                'factors': ['Developer tools', 'Fast feedback', 'Measurable value']
            },
            'recommendation': {
                'years': 5,
                'milestones': [
                    {'year': 2020, 'event': 'Research papers'},
                    {'year': 2023, 'event': 'Early production'},
                    {'year': 2025, 'event': 'Mature systems'},
                ],
                'factors': ['Data quality', 'Personalization', 'Business metrics']
            },
            'general': {
                'years': 5,
                'milestones': [
                    {'year': 0, 'event': 'Demo that works in controlled setting'},
                    {'year': 2, 'event': 'Alpha/beta with real users'},
                    {'year': 5, 'event': 'Production at scale'},
                ],
                'factors': ['Engineering rigor', 'Testing', 'Refinement', 'Scale']
            }
        }
        
        timeline = domain_timelines.get(domain, domain_timelines['general'])
        
        # Current LLM application status
        llm_status = {
            'year_number': 1,
            'total_years': 'N (unknown)',
            'current_phase': 'Year 1 of N for LLM applications',
            'completed': '0 to 1 demos',
            'next_phase': '1 to N products'
        }
        
        return {
            'domain': domain,
            'estimated_years': timeline['years'],
            'milestones': timeline['milestones'],
            'complexity_factors': timeline['factors'],
            'llm_application_status': llm_status,
            'gap': 'World of difference between demo and product that operates reliably at scale',
            'required': [
                'Rigorous engineering',
                'Extensive testing',
                'Continuous refinement',
                'Operational excellence'
            ],
            'self_driving_lesson': '35 years from neural net (1988) to commercial product (2023)'
        }
    
    def track_cost_history(self,
                          cost_per_query: float,
                          timestamp: Optional[str] = None) -> Dict[str, Any]:
        """
        Track cost over time
        
        Args:
            cost_per_query: Current cost
            timestamp: Optional timestamp
        
        Returns:
            Cost tracking result
        """
        entry = {
            'timestamp': timestamp or datetime.now().isoformat(),
            'cost_per_query': cost_per_query
        }
        
        self._cost_history.append(entry)
        
        # Calculate trend
        if len(self._cost_history) >= 2:
            recent_costs = [e['cost_per_query'] for e in self._cost_history[-5:]]
            if recent_costs[-1] < recent_costs[0] * 0.9:
                trend = CostTrend.DECREASING
            elif recent_costs[-1] > recent_costs[0] * 1.1:
                trend = CostTrend.INCREASING
            else:
                trend = CostTrend.STABLE
            
            self._metrics['cost_trend'] = trend.value
        
        return {
            'tracked': True,
            'current_cost': cost_per_query,
            'history_size': len(self._cost_history),
            'trend': self._metrics['cost_trend']
        }
    
    def analyze_maturity_progression(self, 
                                    application_name: str,
                                    current_stage: str) -> Dict[str, Any]:
        """
        Analyze progression through maturity stages
        
        Pattern: Infeasible → Research → Demo → Premium → Commodity
        
        Args:
            application_name: Name of application
            current_stage: Current maturity stage
        
        Returns:
            Maturity analysis
        """
        stage = MaturityStage(current_stage)
        
        # Typical progression timeline
        progression = {
            MaturityStage.INFEASIBLE: {
                'next_stage': MaturityStage.RESEARCH,
                'typical_duration_years': 3,
                'focus': 'Wait for cost decrease or find new approach'
            },
            MaturityStage.RESEARCH: {
                'next_stage': MaturityStage.DEMO,
                'typical_duration_years': 2,
                'focus': 'Research papers, proof of concepts'
            },
            MaturityStage.DEMO: {
                'next_stage': MaturityStage.PREMIUM,
                'typical_duration_years': 2,
                'focus': 'Floor demos, controlled settings, magic moments'
            },
            MaturityStage.PREMIUM: {
                'next_stage': MaturityStage.COMMODITY,
                'typical_duration_years': 3,
                'focus': 'Premium feature, reliable at scale, production ready'
            },
            MaturityStage.COMMODITY: {
                'next_stage': MaturityStage.UBIQUITOUS,
                'typical_duration_years': 5,
                'focus': 'Commodity feature, everywhere, expected'
            },
            MaturityStage.UBIQUITOUS: {
                'next_stage': None,
                'typical_duration_years': 0,
                'focus': 'Ubiquitous, table stakes, standard'
            }
        }
        
        current = progression[stage]
        
        return {
            'application': application_name,
            'current_stage': stage.value,
            'next_stage': current['next_stage'].value if current['next_stage'] else 'None (final)',
            'typical_duration_years': current['typical_duration_years'],
            'current_focus': current['focus'],
            'progression_path': [s.value for s in MaturityStage],
            'strategic_fact': 'Infeasible today → premium (few years) → commodity (shortly after)',
            'build_accordingly': 'Design systems and organizations knowing this trajectory'
        }
    
    def assess_demo_production_gap(self,
                                  current_capabilities: Dict[str, bool]) -> Dict[str, Any]:
        """
        Assess gap between demo and production
        
        Pattern: Demo ≠ Production (0 to 1 vs 1 to N)
        
        Args:
            current_capabilities: Dict of production capabilities
        
        Returns:
            Gap assessment
        """
        # Production requirements
        production_requirements = {
            'reliability': 'Operates reliably at scale',
            'monitoring': 'Production monitoring and observability',
            'error_handling': 'Graceful error handling and recovery',
            'testing': 'Comprehensive testing and validation',
            'security': 'Security and privacy guarantees',
            'scalability': 'Handles production traffic',
            'maintenance': 'Maintainable and debuggable',
            'compliance': 'Regulatory compliance'
        }
        
        # Check capabilities
        met_requirements = sum(1 for req in production_requirements if current_capabilities.get(req, False))
        total_requirements = len(production_requirements)
        
        production_ready_pct = met_requirements / total_requirements
        
        if production_ready_pct >= 0.90:
            phase = "1 to N (Production)"
            gap = "Small"
        elif production_ready_pct >= 0.70:
            phase = "0.5 to 1 (Beta)"
            gap = "Medium"
        elif production_ready_pct >= 0.30:
            phase = "0.1 to 0.5 (Alpha)"
            gap = "Large"
        else:
            phase = "0 to 1 (Demo)"
            gap = "Very Large"
        
        missing = [req for req in production_requirements if not current_capabilities.get(req, False)]
        
        return {
            'current_phase': phase,
            'gap_size': gap,
            'production_ready_pct': production_ready_pct,
            'requirements_met': met_requirements,
            'requirements_total': total_requirements,
            'missing_requirements': missing,
            'demo_characteristics': [
                'Works in controlled setting',
                'Few lines of code',
                'Magic moments',
                'Fun to build'
            ],
            'production_characteristics': [
                'Operates reliably at scale',
                'Rigorous engineering',
                'Extensive testing',
                'Continuous refinement'
            ],
            'time_to_production': self._estimate_gap_closure_time(production_ready_pct),
            'lesson': 'World of difference between demo and product - like self-driving (35 years!)'
        }
    
    def _estimate_gap_closure_time(self, readiness_pct: float) -> str:
        """Estimate time to close production gap"""
        if readiness_pct >= 0.90:
            return "Ready now"
        elif readiness_pct >= 0.70:
            return "3-6 months"
        elif readiness_pct >= 0.50:
            return "6-12 months"
        elif readiness_pct >= 0.30:
            return "1-2 years"
        else:
            return "2+ years (significant engineering required)"
    
    def get_cost_metrics(self) -> Dict[str, Any]:
        """Get cost optimization metrics"""
        return {
            'current_cost_per_query': self._metrics['current_cost_per_query'],
            'years_to_feasibility': self._metrics['years_to_feasibility'],
            'cost_trend': self._metrics['cost_trend'],
            'maturity_stage': self._metrics['maturity_stage'],
            'annual_cost_reduction': f"{self.annual_cost_reduction:.0%}",
            'feasibility_threshold': self.feasibility_threshold,
            'cost_history_size': len(self._cost_history),
            'projections_count': len(self._feasibility_projections),
            'strategic_principles': [
                'Infeasible today -> premium (years) -> commodity (shortly after)',
                'Build systems knowing costs will plummet (Moore Law for AI)',
                'Demo != Production (35 years for self-driving)',
                'Year 1 of N for LLM applications',
                'Rigorous engineering > magic demos',
                'Economic feasibility changes over time',
                '0 to 1 demos fun, but time for 1 to N products'
            ]
        }
