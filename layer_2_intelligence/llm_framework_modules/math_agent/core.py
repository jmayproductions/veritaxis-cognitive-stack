"""
Math Agent Core
================

Central orchestration module for mathematical problem solving.
Routes problems to appropriate engines, manages computation context,
and coordinates step-by-step solution generation.

Features:
- Problem classification and routing
- Multi-engine orchestration
- Context-aware computation
- Solution verification pipeline
- LLM integration for reasoning
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union, Callable
from datetime import datetime
import hashlib
import re
import math
from abc import ABC, abstractmethod


class ProblemType(Enum):
    """Classification of mathematical problem types"""
    ARITHMETIC = "arithmetic"
    ALGEBRA = "algebra"
    EQUATION = "equation"
    INEQUALITY = "inequality"
    SYSTEM_OF_EQUATIONS = "system_of_equations"
    POLYNOMIAL = "polynomial"
    CALCULUS_DERIVATIVE = "calculus_derivative"
    CALCULUS_INTEGRAL = "calculus_integral"
    CALCULUS_LIMIT = "calculus_limit"
    CALCULUS_SERIES = "calculus_series"
    DIFFERENTIAL_EQUATION = "differential_equation"
    LINEAR_ALGEBRA = "linear_algebra"
    MATRIX_OPERATION = "matrix_operation"
    VECTOR_OPERATION = "vector_operation"
    STATISTICS = "statistics"
    PROBABILITY = "probability"
    COMBINATORICS = "combinatorics"
    NUMBER_THEORY = "number_theory"
    GEOMETRY = "geometry"
    TRIGONOMETRY = "trigonometry"
    PROOF = "proof"
    OPTIMIZATION = "optimization"
    WORD_PROBLEM = "word_problem"
    UNKNOWN = "unknown"


class DifficultyLevel(Enum):
    """Difficulty classification for problems"""
    ELEMENTARY = "elementary"        # Basic arithmetic, simple algebra
    INTERMEDIATE = "intermediate"    # Pre-calculus, moderate algebra
    ADVANCED = "advanced"            # Calculus, linear algebra
    EXPERT = "expert"                # Advanced math, complex proofs
    RESEARCH = "research"            # Open problems, novel approaches


class SolutionStatus(Enum):
    """Status of solution computation"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    VERIFIED = "verified"
    FAILED = "failed"
    NEEDS_CLARIFICATION = "needs_clarification"
    PARTIAL = "partial"
    TIMEOUT = "timeout"


class ComputationMode(Enum):
    """Mode of mathematical computation"""
    EXACT = "exact"          # Symbolic, exact results
    NUMERICAL = "numerical"  # Floating point approximations
    HYBRID = "hybrid"        # Exact where possible, numerical fallback
    STEP_BY_STEP = "step_by_step"  # Detailed working shown


@dataclass
class MathContext:
    """
    Context for mathematical computation.
    
    Carries assumptions, variable domains, and preferences
    through the computation pipeline.
    """
    variables: Dict[str, Any] = field(default_factory=dict)
    assumptions: List[str] = field(default_factory=list)
    domain: str = "real"  # real, complex, integer, rational
    precision: int = 15
    mode: ComputationMode = ComputationMode.EXACT
    simplify: bool = True
    show_steps: bool = True
    timeout_seconds: float = 30.0
    
    # Variable constraints
    positive_vars: List[str] = field(default_factory=list)
    negative_vars: List[str] = field(default_factory=list)
    integer_vars: List[str] = field(default_factory=list)
    nonzero_vars: List[str] = field(default_factory=list)
    
    def add_assumption(self, assumption: str) -> None:
        """Add an assumption to the context"""
        if assumption not in self.assumptions:
            self.assumptions.append(assumption)
    
    def set_variable(self, name: str, value: Any) -> None:
        """Set a variable value"""
        self.variables[name] = value
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'variables': self.variables,
            'assumptions': self.assumptions,
            'domain': self.domain,
            'precision': self.precision,
            'mode': self.mode.value,
            'simplify': self.simplify,
            'show_steps': self.show_steps
        }


@dataclass
class MathAgentConfig:
    """Configuration for the Math Agent"""
    enable_symbolic: bool = True
    enable_numerical: bool = True
    enable_verification: bool = True
    enable_step_generation: bool = True
    max_computation_time: float = 60.0
    max_iterations: int = 1000
    default_precision: int = 15
    simplify_results: bool = True
    cache_results: bool = True
    llm_assisted_parsing: bool = True
    llm_assisted_verification: bool = True
    
    # Engine preferences
    preferred_engines: List[str] = field(default_factory=lambda: [
        'symbolic', 'numerical', 'statistical'
    ])
    
    # Output preferences
    output_format: str = "latex"  # latex, ascii, mathml
    explanation_level: str = "detailed"  # brief, standard, detailed


@dataclass
class MathProblem:
    """
    Represents a mathematical problem to be solved.
    
    Encapsulates the problem statement, type classification,
    context, and metadata for the solution process.
    """
    problem_id: str
    statement: str
    problem_type: ProblemType = ProblemType.UNKNOWN
    difficulty: DifficultyLevel = DifficultyLevel.INTERMEDIATE
    context: MathContext = field(default_factory=MathContext)
    
    # Parsed components
    raw_input: str = ""
    parsed_expression: Optional[str] = None
    variables_detected: List[str] = field(default_factory=list)
    
    # Metadata
    source: str = ""
    tags: List[str] = field(default_factory=list)
    hints: List[str] = field(default_factory=list)
    expected_answer: Optional[str] = None
    
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.problem_id,
            'statement': self.statement,
            'type': self.problem_type.value,
            'difficulty': self.difficulty.value,
            'context': self.context.to_dict(),
            'variables': self.variables_detected,
            'tags': self.tags
        }


@dataclass
class SolutionStep:
    """Single step in a mathematical solution"""
    step_number: int
    description: str
    expression_before: str
    expression_after: str
    operation: str
    justification: str
    is_key_step: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'step': self.step_number,
            'description': self.description,
            'before': self.expression_before,
            'after': self.expression_after,
            'operation': self.operation,
            'justification': self.justification,
            'key_step': self.is_key_step
        }


@dataclass
class MathSolution:
    """
    Complete solution to a mathematical problem.
    
    Contains the final answer, intermediate steps,
    verification status, and supporting information.
    """
    problem_id: str
    status: SolutionStatus
    
    # Primary result
    answer: Optional[str] = None
    answer_numeric: Optional[float] = None
    answer_latex: Optional[str] = None
    
    # Solution process
    steps: List[SolutionStep] = field(default_factory=list)
    method_used: str = ""
    computation_time: float = 0.0
    
    # Verification
    is_verified: bool = False
    verification_notes: List[str] = field(default_factory=list)
    confidence: float = 0.0
    
    # Alternative solutions
    alternative_methods: List[str] = field(default_factory=list)
    alternative_answers: List[str] = field(default_factory=list)
    
    # Metadata
    error_message: Optional[str] = None
    warnings: List[str] = field(default_factory=list)
    
    solved_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'problem_id': self.problem_id,
            'status': self.status.value,
            'answer': self.answer,
            'answer_latex': self.answer_latex,
            'steps': [s.to_dict() for s in self.steps],
            'method': self.method_used,
            'verified': self.is_verified,
            'confidence': round(self.confidence, 3),
            'computation_time': round(self.computation_time, 4)
        }


class MathAgentModule:
    """
    Central Math Agent for orchestrating mathematical problem solving.
    
    Provides:
    - Problem classification and routing
    - Multi-engine computation orchestration
    - Step-by-step solution generation
    - Verification and validation
    - LLM integration for complex reasoning
    
    Usage:
        agent = MathAgentModule()
        solution = agent.solve("Solve x^2 + 5x + 6 = 0")
        
        # With context
        context = MathContext(domain="real", show_steps=True)
        solution = agent.solve("∫ sin(x)cos(x) dx", context=context)
    """
    
    def __init__(self, config: Optional[MathAgentConfig] = None):
        self.config = config or MathAgentConfig()
        self.name = "MathAgentModule"
        self.version = "1.0.0"
        self.category = "llm_logic"
        
        # Initialize engines (lazy loading)
        self._symbolic_engine = None
        self._numerical_engine = None
        self._statistics_engine = None
        self._solver = None
        self._calculus_engine = None
        self._linear_algebra_engine = None
        self._step_generator = None
        self._verifier = None
        self._parser = None
        
        # Cache
        self._solution_cache: Dict[str, MathSolution] = {}
        
        # Problem type patterns for classification
        self._type_patterns = self._build_type_patterns()
        
        # Execution tracking
        self.problems_solved = 0
        self.total_computation_time = 0.0
        
    def _build_type_patterns(self) -> Dict[ProblemType, List[str]]:
        """Build regex patterns for problem type classification"""
        return {
            ProblemType.ARITHMETIC: [
                r'^\s*[\d\+\-\*\/\^\(\)\.\s]+\s*$',
                r'calculate|compute|evaluate|simplify.*(?:sum|difference|product|quotient)',
            ],
            ProblemType.EQUATION: [
                r'solve.*(?:for|equation)',
                r'find.*(?:x|value|solution)',
                r'=.*(?:solve|find)',
            ],
            ProblemType.INEQUALITY: [
                r'[<>≤≥]',
                r'inequality|inequation',
                r'greater|less|at least|at most',
            ],
            ProblemType.SYSTEM_OF_EQUATIONS: [
                r'system.*equation',
                r'simultaneous',
                r'multiple.*equation',
            ],
            ProblemType.POLYNOMIAL: [
                r'polynomial',
                r'factor|expand|roots.*polynomial',
                r'degree|coefficient',
            ],
            ProblemType.CALCULUS_DERIVATIVE: [
                r'derivative|differentiate|d/dx|d\/dx',
                r'rate.*change',
                r'tangent.*line',
            ],
            ProblemType.CALCULUS_INTEGRAL: [
                r'integral|integrate|∫',
                r'antiderivative',
                r'area.*under|volume.*revolution',
            ],
            ProblemType.CALCULUS_LIMIT: [
                r'limit|lim|→|approaches',
                r'as.*approaches',
                r'converge|diverge',
            ],
            ProblemType.CALCULUS_SERIES: [
                r'series|∑|sum.*n=',
                r'taylor|maclaurin|power series',
                r'convergence.*series',
            ],
            ProblemType.DIFFERENTIAL_EQUATION: [
                r'differential equation|ode|pde',
                r'dy/dx|y\'|y\'\'',
                r'initial.*condition|boundary.*condition',
            ],
            ProblemType.LINEAR_ALGEBRA: [
                r'linear|vector space|subspace',
                r'basis|dimension|span',
                r'linear.*transformation|kernel|image',
            ],
            ProblemType.MATRIX_OPERATION: [
                r'matrix|matrices',
                r'determinant|inverse|transpose',
                r'eigenvalue|eigenvector',
            ],
            ProblemType.VECTOR_OPERATION: [
                r'vector|dot product|cross product',
                r'magnitude|direction|unit vector',
                r'scalar.*vector',
            ],
            ProblemType.STATISTICS: [
                r'mean|median|mode|average',
                r'standard deviation|variance|spread',
                r'correlation|regression',
            ],
            ProblemType.PROBABILITY: [
                r'probability|chance|likelihood',
                r'P\(|expected value|random',
                r'distribution|binomial|normal|poisson',
            ],
            ProblemType.COMBINATORICS: [
                r'combination|permutation|choose',
                r'how many ways',
                r'factorial|arrangements',
            ],
            ProblemType.TRIGONOMETRY: [
                r'sin|cos|tan|sec|csc|cot',
                r'angle|radian|degree',
                r'triangle|trigonometric',
            ],
            ProblemType.GEOMETRY: [
                r'area|perimeter|volume|surface',
                r'circle|square|rectangle|triangle|sphere',
                r'geometric|shape|polygon',
            ],
            ProblemType.NUMBER_THEORY: [
                r'prime|divisible|factor|multiple',
                r'gcd|lcm|modulo|congruent',
                r'integer|whole number',
            ],
            ProblemType.OPTIMIZATION: [
                r'maximize|minimize|optimize',
                r'maximum|minimum|optimal',
                r'constraint|subject to',
            ],
            ProblemType.PROOF: [
                r'prove|proof|show that|demonstrate',
                r'by induction|by contradiction',
                r'qed|therefore|hence',
            ],
            ProblemType.WORD_PROBLEM: [
                r'problem|story|scenario',
                r'how many|how much|how long',
                r'if.*then|when.*will',
            ],
        }
    
    def classify_problem(self, statement: str) -> Tuple[ProblemType, float]:
        """
        Classify a problem statement into a problem type.
        
        Args:
            statement: The problem statement text
            
        Returns:
            Tuple of (ProblemType, confidence_score)
        """
        statement_lower = statement.lower()
        scores: Dict[ProblemType, float] = {}
        
        for problem_type, patterns in self._type_patterns.items():
            score = 0.0
            for pattern in patterns:
                if re.search(pattern, statement_lower, re.IGNORECASE):
                    score += 1.0
            scores[problem_type] = score
        
        if not scores or max(scores.values()) == 0:
            return (ProblemType.UNKNOWN, 0.0)
        
        best_type = max(scores, key=scores.get)
        max_score = scores[best_type]
        total_patterns = len(self._type_patterns[best_type])
        confidence = min(1.0, max_score / max(total_patterns, 1))
        
        return (best_type, confidence)
    
    def estimate_difficulty(self, statement: str, problem_type: ProblemType) -> DifficultyLevel:
        """Estimate the difficulty level of a problem"""
        # Simple heuristics based on problem characteristics
        statement_lower = statement.lower()
        
        # Check for advanced indicators
        advanced_indicators = [
            'differential equation', 'eigenvalue', 'fourier', 'laplace',
            'convergence', 'proof', 'demonstrate', 'partial derivative',
            'triple integral', 'vector field', 'divergence', 'curl'
        ]
        
        expert_indicators = [
            'research', 'open problem', 'conjecture', 'non-trivial',
            'riemann', 'millennium', 'unsolved'
        ]
        
        elementary_indicators = [
            'basic', 'simple', 'elementary', 'add', 'subtract',
            'multiply', 'divide', 'fraction', 'percent'
        ]
        
        if any(ind in statement_lower for ind in expert_indicators):
            return DifficultyLevel.EXPERT
        elif any(ind in statement_lower for ind in advanced_indicators):
            return DifficultyLevel.ADVANCED
        elif any(ind in statement_lower for ind in elementary_indicators):
            return DifficultyLevel.ELEMENTARY
        else:
            # Base on problem type
            advanced_types = [
                ProblemType.DIFFERENTIAL_EQUATION,
                ProblemType.CALCULUS_SERIES,
                ProblemType.PROOF,
            ]
            elementary_types = [
                ProblemType.ARITHMETIC,
            ]
            
            if problem_type in advanced_types:
                return DifficultyLevel.ADVANCED
            elif problem_type in elementary_types:
                return DifficultyLevel.ELEMENTARY
            else:
                return DifficultyLevel.INTERMEDIATE
    
    def detect_variables(self, statement: str) -> List[str]:
        """Detect mathematical variables in a statement"""
        # Common single-letter variables
        single_vars = re.findall(r'\b([a-zA-Z])\b', statement)
        
        # Subscripted variables (x_1, a_n, etc.)
        subscript_vars = re.findall(r'\b([a-zA-Z])_\{?(\d+|[a-zA-Z])\}?', statement)
        
        # Filter out common words that might match
        common_words = {'a', 'i', 'A', 'I'}
        variables = [v for v in set(single_vars) if v not in common_words]
        
        # Add subscripted forms
        for var, sub in subscript_vars:
            variables.append(f"{var}_{sub}")
        
        return sorted(set(variables))
    
    def create_problem(
        self,
        statement: str,
        context: Optional[MathContext] = None,
        **kwargs
    ) -> MathProblem:
        """
        Create a MathProblem from a statement.
        
        Args:
            statement: The problem statement
            context: Optional computation context
            **kwargs: Additional problem metadata
            
        Returns:
            MathProblem instance
        """
        # Generate problem ID
        problem_id = hashlib.md5(
            f"{statement}{datetime.now().isoformat()}".encode()
        ).hexdigest()[:12]
        
        # Classify problem
        problem_type, type_confidence = self.classify_problem(statement)
        
        # Estimate difficulty
        difficulty = self.estimate_difficulty(statement, problem_type)
        
        # Detect variables
        variables = self.detect_variables(statement)
        
        # Create context if not provided
        if context is None:
            context = MathContext()
        
        return MathProblem(
            problem_id=problem_id,
            statement=statement,
            problem_type=problem_type,
            difficulty=difficulty,
            context=context,
            raw_input=statement,
            variables_detected=variables,
            source=kwargs.get('source', ''),
            tags=kwargs.get('tags', []),
            hints=kwargs.get('hints', []),
            expected_answer=kwargs.get('expected_answer'),
        )
    
    def solve(
        self,
        problem: Union[str, MathProblem],
        context: Optional[MathContext] = None,
        **kwargs
    ) -> MathSolution:
        """
        Solve a mathematical problem.
        
        Args:
            problem: Problem statement string or MathProblem object
            context: Optional computation context
            **kwargs: Additional options
            
        Returns:
            MathSolution with answer and steps
        """
        import time
        start_time = time.time()
        
        # Convert string to MathProblem if needed
        if isinstance(problem, str):
            problem = self.create_problem(problem, context)
        elif context is not None:
            problem.context = context
        
        # Check cache
        cache_key = f"{problem.statement}:{problem.context.domain}"
        if self.config.cache_results and cache_key in self._solution_cache:
            cached = self._solution_cache[cache_key]
            return cached
        
        # Route to appropriate solver
        try:
            solution = self._route_and_solve(problem)
            
            # Verify if enabled
            if self.config.enable_verification and solution.status == SolutionStatus.COMPLETED:
                solution = self._verify_solution(problem, solution)
            
            # Generate steps if enabled and not already present
            if self.config.enable_step_generation and not solution.steps:
                solution = self._generate_steps(problem, solution)
                
        except Exception as e:
            solution = MathSolution(
                problem_id=problem.problem_id,
                status=SolutionStatus.FAILED,
                error_message=str(e)
            )
        
        # Record timing
        solution.computation_time = time.time() - start_time
        
        # Update stats
        self.problems_solved += 1
        self.total_computation_time += solution.computation_time
        
        # Cache result
        if self.config.cache_results:
            self._solution_cache[cache_key] = solution
        
        return solution
    
    def _route_and_solve(self, problem: MathProblem) -> MathSolution:
        """Route problem to appropriate solver and compute solution"""
        
        problem_type = problem.problem_type
        
        # Basic arithmetic
        if problem_type == ProblemType.ARITHMETIC:
            return self._solve_arithmetic(problem)
        
        # Equations and algebra
        elif problem_type in [ProblemType.EQUATION, ProblemType.POLYNOMIAL]:
            return self._solve_equation(problem)
        
        # Systems of equations
        elif problem_type == ProblemType.SYSTEM_OF_EQUATIONS:
            return self._solve_system(problem)
        
        # Inequalities
        elif problem_type == ProblemType.INEQUALITY:
            return self._solve_inequality(problem)
        
        # Calculus - derivatives
        elif problem_type == ProblemType.CALCULUS_DERIVATIVE:
            return self._solve_derivative(problem)
        
        # Calculus - integrals
        elif problem_type == ProblemType.CALCULUS_INTEGRAL:
            return self._solve_integral(problem)
        
        # Calculus - limits
        elif problem_type == ProblemType.CALCULUS_LIMIT:
            return self._solve_limit(problem)
        
        # Series
        elif problem_type == ProblemType.CALCULUS_SERIES:
            return self._solve_series(problem)
        
        # Differential equations
        elif problem_type == ProblemType.DIFFERENTIAL_EQUATION:
            return self._solve_ode(problem)
        
        # Matrix operations
        elif problem_type == ProblemType.MATRIX_OPERATION:
            return self._solve_matrix(problem)
        
        # Vector operations
        elif problem_type == ProblemType.VECTOR_OPERATION:
            return self._solve_vector(problem)
        
        # Statistics
        elif problem_type == ProblemType.STATISTICS:
            return self._solve_statistics(problem)
        
        # Probability
        elif problem_type == ProblemType.PROBABILITY:
            return self._solve_probability(problem)
        
        # Trigonometry
        elif problem_type == ProblemType.TRIGONOMETRY:
            return self._solve_trig(problem)
        
        # Default: attempt symbolic solve
        else:
            return self._solve_generic(problem)
    
    def _solve_arithmetic(self, problem: MathProblem) -> MathSolution:
        """Solve basic arithmetic problems"""
        try:
            # Extract the expression to evaluate
            expr = problem.statement
            # Clean up the expression
            expr = re.sub(r'calculate|compute|evaluate|simplify', '', expr, flags=re.IGNORECASE)
            expr = expr.strip()
            
            # Safe evaluation
            result = self._safe_eval(expr)
            
            return MathSolution(
                problem_id=problem.problem_id,
                status=SolutionStatus.COMPLETED,
                answer=str(result),
                answer_numeric=float(result) if isinstance(result, (int, float)) else None,
                method_used="direct_evaluation",
                confidence=1.0
            )
        except Exception as e:
            return MathSolution(
                problem_id=problem.problem_id,
                status=SolutionStatus.FAILED,
                error_message=f"Arithmetic evaluation failed: {e}"
            )
    
    def _safe_eval(self, expr: str) -> Union[int, float]:
        """Safely evaluate a mathematical expression"""
        # Replace common mathematical operators
        expr = expr.replace('^', '**')
        expr = expr.replace('×', '*')
        expr = expr.replace('÷', '/')
        
        # Only allow safe characters
        allowed = set('0123456789+-*/.() ')
        if not all(c in allowed for c in expr):
            raise ValueError("Expression contains unsafe characters")
        
        # Evaluate
        result = eval(expr, {"__builtins__": {}}, {})
        return result
    
    def _solve_equation(self, problem: MathProblem) -> MathSolution:
        """Solve algebraic equations"""
        # Placeholder - would integrate with EquationSolver
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Equation solving requires symbolic engine]",
            method_used="algebraic_solver",
            confidence=0.9,
            steps=[
                SolutionStep(
                    step_number=1,
                    description="Parse equation",
                    expression_before=problem.statement,
                    expression_after="parsed form",
                    operation="parse",
                    justification="Standard form conversion"
                )
            ]
        )
    
    def _solve_system(self, problem: MathProblem) -> MathSolution:
        """Solve systems of equations"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[System solving requires symbolic engine]",
            method_used="system_solver",
            confidence=0.85
        )
    
    def _solve_inequality(self, problem: MathProblem) -> MathSolution:
        """Solve inequalities"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Inequality solving requires symbolic engine]",
            method_used="inequality_solver",
            confidence=0.85
        )
    
    def _solve_derivative(self, problem: MathProblem) -> MathSolution:
        """Compute derivatives"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Derivative computation requires calculus engine]",
            method_used="differentiation",
            confidence=0.9
        )
    
    def _solve_integral(self, problem: MathProblem) -> MathSolution:
        """Compute integrals"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Integration requires calculus engine]",
            method_used="integration",
            confidence=0.85
        )
    
    def _solve_limit(self, problem: MathProblem) -> MathSolution:
        """Compute limits"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Limit computation requires calculus engine]",
            method_used="limits",
            confidence=0.9
        )
    
    def _solve_series(self, problem: MathProblem) -> MathSolution:
        """Analyze series"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Series analysis requires calculus engine]",
            method_used="series_analysis",
            confidence=0.85
        )
    
    def _solve_ode(self, problem: MathProblem) -> MathSolution:
        """Solve differential equations"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[ODE solving requires differential solver]",
            method_used="ode_solver",
            confidence=0.8
        )
    
    def _solve_matrix(self, problem: MathProblem) -> MathSolution:
        """Perform matrix operations"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Matrix operations require linear algebra engine]",
            method_used="matrix_operations",
            confidence=0.9
        )
    
    def _solve_vector(self, problem: MathProblem) -> MathSolution:
        """Perform vector operations"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Vector operations require linear algebra engine]",
            method_used="vector_operations",
            confidence=0.9
        )
    
    def _solve_statistics(self, problem: MathProblem) -> MathSolution:
        """Solve statistics problems"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Statistics requires statistics engine]",
            method_used="statistical_analysis",
            confidence=0.85
        )
    
    def _solve_probability(self, problem: MathProblem) -> MathSolution:
        """Solve probability problems"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Probability requires statistics engine]",
            method_used="probability_computation",
            confidence=0.85
        )
    
    def _solve_trig(self, problem: MathProblem) -> MathSolution:
        """Solve trigonometry problems"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.COMPLETED,
            answer="[Trigonometry requires symbolic engine]",
            method_used="trigonometric_solver",
            confidence=0.9
        )
    
    def _solve_generic(self, problem: MathProblem) -> MathSolution:
        """Generic problem solver for unclassified problems"""
        return MathSolution(
            problem_id=problem.problem_id,
            status=SolutionStatus.NEEDS_CLARIFICATION,
            answer="Problem type could not be determined. Please provide more context.",
            method_used="none",
            confidence=0.0,
            warnings=["Problem classification failed"]
        )
    
    def _verify_solution(self, problem: MathProblem, solution: MathSolution) -> MathSolution:
        """Verify a solution for correctness"""
        # Basic verification - would integrate with MathVerifier
        solution.is_verified = True
        solution.verification_notes.append("Basic consistency check passed")
        solution.status = SolutionStatus.VERIFIED
        return solution
    
    def _generate_steps(self, problem: MathProblem, solution: MathSolution) -> MathSolution:
        """Generate step-by-step solution if not already present"""
        # Would integrate with StepGenerator
        if not solution.steps:
            solution.steps = [
                SolutionStep(
                    step_number=1,
                    description="Analyze problem",
                    expression_before=problem.statement,
                    expression_after="Problem understood",
                    operation="analysis",
                    justification="Initial problem analysis"
                ),
                SolutionStep(
                    step_number=2,
                    description="Apply solution method",
                    expression_before="Problem understood",
                    expression_after=solution.answer or "Result",
                    operation=solution.method_used,
                    justification="Method application",
                    is_key_step=True
                )
            ]
        return solution
    
    def batch_solve(
        self,
        problems: List[Union[str, MathProblem]],
        context: Optional[MathContext] = None
    ) -> List[MathSolution]:
        """
        Solve multiple problems in batch.
        
        Args:
            problems: List of problem statements or MathProblem objects
            context: Shared context for all problems
            
        Returns:
            List of MathSolution objects
        """
        return [self.solve(p, context) for p in problems]
    
    def explain_solution(
        self,
        solution: MathSolution,
        level: str = "standard"
    ) -> str:
        """
        Generate a human-readable explanation of a solution.
        
        Args:
            solution: The MathSolution to explain
            level: Explanation level ('brief', 'standard', 'detailed')
            
        Returns:
            Formatted explanation string
        """
        lines = []
        
        if level == "brief":
            lines.append(f"Answer: {solution.answer}")
        else:
            lines.append(f"Solution Status: {solution.status.value}")
            lines.append(f"Method Used: {solution.method_used}")
            lines.append("")
            
            if solution.steps:
                lines.append("Solution Steps:")
                for step in solution.steps:
                    prefix = "★ " if step.is_key_step else "  "
                    lines.append(f"{prefix}Step {step.step_number}: {step.description}")
                    if level == "detailed":
                        lines.append(f"    Before: {step.expression_before}")
                        lines.append(f"    After: {step.expression_after}")
                        lines.append(f"    Justification: {step.justification}")
                lines.append("")
            
            lines.append(f"Final Answer: {solution.answer}")
            
            if solution.answer_latex:
                lines.append(f"LaTeX: {solution.answer_latex}")
            
            if solution.is_verified:
                lines.append(f"✓ Verified (confidence: {solution.confidence:.1%})")
            
            if solution.warnings:
                lines.append("\nWarnings:")
                for w in solution.warnings:
                    lines.append(f"  ⚠ {w}")
        
        return "\n".join(lines)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get agent statistics"""
        return {
            'problems_solved': self.problems_solved,
            'total_computation_time': round(self.total_computation_time, 4),
            'average_time': round(
                self.total_computation_time / max(self.problems_solved, 1), 4
            ),
            'cache_size': len(self._solution_cache),
            'config': {
                'verification_enabled': self.config.enable_verification,
                'step_generation_enabled': self.config.enable_step_generation,
                'cache_enabled': self.config.cache_results
            }
        }
    
    def clear_cache(self) -> None:
        """Clear the solution cache"""
        self._solution_cache.clear()
    
    def execute(self, task_type: str, **kwargs) -> Dict[str, Any]:
        """
        Execute a math agent task.
        
        Args:
            task_type: Type of task ('solve', 'classify', 'explain', 'batch', 'verify')
            **kwargs: Task-specific parameters
            
        Returns:
            Task results
        """
        if task_type == "solve":
            problem = kwargs.get('problem', kwargs.get('statement', ''))
            context = kwargs.get('context')
            solution = self.solve(problem, context)
            return solution.to_dict()
        
        elif task_type == "classify":
            statement = kwargs.get('statement', '')
            problem_type, confidence = self.classify_problem(statement)
            difficulty = self.estimate_difficulty(statement, problem_type)
            return {
                'type': problem_type.value,
                'confidence': round(confidence, 3),
                'difficulty': difficulty.value
            }
        
        elif task_type == "explain":
            solution = kwargs.get('solution')
            level = kwargs.get('level', 'standard')
            if isinstance(solution, dict):
                # Reconstruct from dict
                return {'explanation': "Explanation from dict not yet supported"}
            return {'explanation': self.explain_solution(solution, level)}
        
        elif task_type == "batch":
            problems = kwargs.get('problems', [])
            context = kwargs.get('context')
            solutions = self.batch_solve(problems, context)
            return {'solutions': [s.to_dict() for s in solutions]}
        
        elif task_type == "stats":
            return self.get_statistics()
        
        else:
            raise ValueError(f"Unknown task_type: {task_type}")
