"""
Hypothesis Testing
==================

Testing and validation framework for hypotheses.
"""

from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class TestMethod(Enum):
    """Hypothesis testing methods"""
    AB_TEST = "ab_test"
    CONTROLLED_EXPERIMENT = "controlled_experiment"
    OBSERVATIONAL_STUDY = "observational_study"
    SIMULATION = "simulation"
    STATISTICAL_TEST = "statistical_test"
    EXPERT_REVIEW = "expert_review"
    USER_STUDY = "user_study"


class TestResult(Enum):
    """Test outcome"""
    SUPPORTED = "supported"
    REFUTED = "refuted"
    INCONCLUSIVE = "inconclusive"
    INSUFFICIENT_DATA = "insufficient_data"


@dataclass
class ExperimentDesign:
    """Experimental design for hypothesis testing"""
    design_id: str
    hypothesis_id: str
    test_method: TestMethod
    
    # Design parameters
    sample_size: int
    duration_hours: Optional[int] = None
    control_group: bool = True
    randomization: bool = True
    
    # Variables
    independent_variables: List[str] = field(default_factory=list)
    dependent_variables: List[str] = field(default_factory=list)
    controlled_variables: List[str] = field(default_factory=list)
    
    # Success criteria
    success_metrics: List[str] = field(default_factory=list)
    significance_level: float = 0.05  # Alpha
    power: float = 0.8  # 1 - Beta
    
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TestPlan:
    """Test plan for a hypothesis"""
    plan_id: str
    hypothesis_id: str
    test_method: TestMethod
    
    # Plan details
    description: str
    design: ExperimentDesign
    
    # Execution
    steps: List[str] = field(default_factory=list)
    resources_required: List[str] = field(default_factory=list)
    estimated_duration_hours: int = 1
    
    # Data collection
    data_collection_methods: List[str] = field(default_factory=list)
    metrics_to_collect: List[str] = field(default_factory=list)
    
    # Analysis
    analysis_methods: List[str] = field(default_factory=list)
    
    # Status
    status: str = "planned"  # planned, in_progress, completed, cancelled
    created_at: datetime = field(default_factory=datetime.now)
    
    metadata: Dict[str, Any] = field(default_factory=dict)


class StatisticalValidator:
    """
    Statistical validation of hypotheses
    """
    
    def __init__(self):
        self.validation_history: List[Dict[str, Any]] = []
    
    def t_test(
        self,
        group_a: List[float],
        group_b: List[float],
        significance_level: float = 0.05
    ) -> Dict[str, Any]:
        """
        Perform t-test (simplified version)
        
        In production, would use scipy.stats.ttest_ind
        """
        # Simplified calculation
        mean_a = sum(group_a) / len(group_a) if group_a else 0
        mean_b = sum(group_b) / len(group_b) if group_b else 0
        
        # Simple variance calculation
        var_a = sum((x - mean_a) ** 2 for x in group_a) / len(group_a) if len(group_a) > 1 else 0
        var_b = sum((x - mean_b) ** 2 for x in group_b) / len(group_b) if len(group_b) > 1 else 0
        
        # Pooled standard error
        n_a, n_b = len(group_a), len(group_b)
        se = ((var_a / n_a) + (var_b / n_b)) ** 0.5 if n_a > 0 and n_b > 0 else 1
        
        # T-statistic
        t_stat = (mean_a - mean_b) / se if se != 0 else 0
        
        # Simplified p-value estimation (not accurate, just for demonstration)
        # In production: use scipy.stats for accurate p-value
        p_value = 0.05 if abs(t_stat) > 1.96 else 0.5
        
        result = {
            'test_type': 't_test',
            'statistic': t_stat,
            'p_value': p_value,
            'significant': p_value < significance_level,
            'means': {'group_a': mean_a, 'group_b': mean_b},
            'sample_sizes': {'group_a': n_a, 'group_b': n_b}
        }
        
        self.validation_history.append(result)
        return result
    
    def chi_square_test(
        self,
        observed: List[int],
        expected: List[int],
        significance_level: float = 0.05
    ) -> Dict[str, Any]:
        """
        Chi-square test (simplified)
        
        In production, would use scipy.stats.chisquare
        """
        if len(observed) != len(expected):
            raise ValueError("Observed and expected must have same length")
        
        # Chi-square statistic
        chi_square = sum(
            ((obs - exp) ** 2) / exp if exp > 0 else 0
            for obs, exp in zip(observed, expected)
        )
        
        # Simplified p-value (not accurate)
        degrees_of_freedom = len(observed) - 1
        p_value = 0.05 if chi_square > 3.84 else 0.5  # Very simplified
        
        result = {
            'test_type': 'chi_square',
            'statistic': chi_square,
            'degrees_of_freedom': degrees_of_freedom,
            'p_value': p_value,
            'significant': p_value < significance_level
        }
        
        self.validation_history.append(result)
        return result
    
    def correlation_test(
        self,
        x_values: List[float],
        y_values: List[float]
    ) -> Dict[str, Any]:
        """
        Calculate correlation coefficient (Pearson's r)
        """
        if len(x_values) != len(y_values) or len(x_values) < 2:
            return {'correlation': 0, 'strength': 'undefined'}
        
        n = len(x_values)
        mean_x = sum(x_values) / n
        mean_y = sum(y_values) / n
        
        # Covariance
        covariance = sum((x - mean_x) * (y - mean_y) for x, y in zip(x_values, y_values)) / n
        
        # Standard deviations
        std_x = (sum((x - mean_x) ** 2 for x in x_values) / n) ** 0.5
        std_y = (sum((y - mean_y) ** 2 for y in y_values) / n) ** 0.5
        
        # Correlation coefficient
        r = covariance / (std_x * std_y) if std_x > 0 and std_y > 0 else 0
        
        # Interpret strength
        abs_r = abs(r)
        if abs_r > 0.7:
            strength = "strong"
        elif abs_r > 0.4:
            strength = "moderate"
        elif abs_r > 0.2:
            strength = "weak"
        else:
            strength = "very_weak"
        
        result = {
            'correlation': r,
            'strength': strength,
            'sample_size': n
        }
        
        self.validation_history.append(result)
        return result


class ABTestValidator:
    """
    A/B testing framework for hypothesis validation
    """
    
    def __init__(self):
        self.tests: Dict[str, Dict[str, Any]] = {}
    
    def create_ab_test(
        self,
        test_id: str,
        hypothesis: str,
        control_group_size: int,
        treatment_group_size: int,
        success_metric: str,
        minimum_detectable_effect: float = 0.05
    ) -> Dict[str, Any]:
        """Create A/B test"""
        test = {
            'test_id': test_id,
            'hypothesis': hypothesis,
            'control_group_size': control_group_size,
            'treatment_group_size': treatment_group_size,
            'success_metric': success_metric,
            'minimum_detectable_effect': minimum_detectable_effect,
            'status': 'created',
            'control_results': [],
            'treatment_results': [],
            'created_at': datetime.now()
        }
        
        self.tests[test_id] = test
        return test
    
    def add_result(
        self,
        test_id: str,
        group: str,  # 'control' or 'treatment'
        value: float
    ):
        """Add result to A/B test"""
        if test_id not in self.tests:
            raise ValueError(f"Test {test_id} not found")
        
        test = self.tests[test_id]
        
        if group == 'control':
            test['control_results'].append(value)
        elif group == 'treatment':
            test['treatment_results'].append(value)
        else:
            raise ValueError("Group must be 'control' or 'treatment'")
    
    def analyze_test(
        self,
        test_id: str,
        significance_level: float = 0.05
    ) -> Dict[str, Any]:
        """Analyze A/B test results"""
        if test_id not in self.tests:
            raise ValueError(f"Test {test_id} not found")
        
        test = self.tests[test_id]
        
        control = test['control_results']
        treatment = test['treatment_results']
        
        if not control or not treatment:
            return {
                'test_id': test_id,
                'result': TestResult.INSUFFICIENT_DATA,
                'message': 'Not enough data collected'
            }
        
        # Calculate means
        mean_control = sum(control) / len(control)
        mean_treatment = sum(treatment) / len(treatment)
        
        # Calculate effect
        effect = (mean_treatment - mean_control) / mean_control if mean_control != 0 else 0
        
        # Simplified statistical test
        validator = StatisticalValidator()
        stat_result = validator.t_test(control, treatment, significance_level)
        
        # Determine result
        if stat_result['significant']:
            if effect > 0:
                result = TestResult.SUPPORTED
            else:
                result = TestResult.REFUTED
        else:
            result = TestResult.INCONCLUSIVE
        
        return {
            'test_id': test_id,
            'result': result,
            'effect_size': effect,
            'control_mean': mean_control,
            'treatment_mean': mean_treatment,
            'statistical_test': stat_result,
            'confidence': 1 - significance_level
        }


class ValidationFramework:
    """
    Comprehensive validation framework
    """
    
    def __init__(self):
        self.validators = {
            'statistical': StatisticalValidator(),
            'ab_test': ABTestValidator()
        }
    
    def get_validator(self, validator_type: str):
        """Get specific validator"""
        return self.validators.get(validator_type)


class HypothesisTester:
    """
    Main hypothesis testing engine
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        
        self.test_plans: Dict[str, TestPlan] = {}
        self.validation_framework = ValidationFramework()
        
        # Test history
        self.test_history: List[Dict[str, Any]] = []
    
    def create_test_plan(
        self,
        hypothesis_id: str,
        test_method: TestMethod,
        description: str,
        design: ExperimentDesign
    ) -> TestPlan:
        """Create test plan for hypothesis"""
        plan_id = f"PLAN-{len(self.test_plans) + 1:04d}"
        
        plan = TestPlan(
            plan_id=plan_id,
            hypothesis_id=hypothesis_id,
            test_method=test_method,
            description=description,
            design=design
        )
        
        self.test_plans[plan_id] = plan
        return plan
    
    def execute_test_plan(
        self,
        plan_id: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute test plan"""
        if plan_id not in self.test_plans:
            raise ValueError(f"Test plan {plan_id} not found")
        
        plan = self.test_plans[plan_id]
        plan.status = "in_progress"
        
        result = {
            'plan_id': plan_id,
            'hypothesis_id': plan.hypothesis_id,
            'test_method': plan.test_method.value,
            'result': TestResult.INCONCLUSIVE,
            'data': data,
            'timestamp': datetime.now()
        }
        
        # Execute based on test method
        if plan.test_method == TestMethod.STATISTICAL_TEST:
            # Run statistical validation
            validator = self.validation_framework.get_validator('statistical')
            
            if 'group_a' in data and 'group_b' in data:
                stat_result = validator.t_test(
                    data['group_a'],
                    data['group_b'],
                    plan.design.significance_level
                )
                
                result['statistical_result'] = stat_result
                
                if stat_result['significant']:
                    result['result'] = TestResult.SUPPORTED
                else:
                    result['result'] = TestResult.INCONCLUSIVE
        
        elif plan.test_method == TestMethod.AB_TEST:
            # A/B test validation
            ab_validator = self.validation_framework.get_validator('ab_test')
            
            if 'test_id' in data:
                ab_result = ab_validator.analyze_test(data['test_id'])
                result['ab_test_result'] = ab_result
                result['result'] = ab_result['result']
        
        plan.status = "completed"
        self.test_history.append(result)
        
        return result
    
    def validate_hypothesis(
        self,
        hypothesis_id: str,
        evidence: List[Dict[str, Any]],
        method: TestMethod = TestMethod.STATISTICAL_TEST
    ) -> TestResult:
        """
        Validate hypothesis with evidence
        
        Returns test result
        """
        # Simple validation logic
        supporting = sum(1 for e in evidence if e.get('supports', False))
        total = len(evidence)
        
        if total == 0:
            return TestResult.INSUFFICIENT_DATA
        
        support_ratio = supporting / total
        
        if support_ratio >= 0.7:
            return TestResult.SUPPORTED
        elif support_ratio <= 0.3:
            return TestResult.REFUTED
        else:
            return TestResult.INCONCLUSIVE
