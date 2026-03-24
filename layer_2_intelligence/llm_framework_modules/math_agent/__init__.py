"""
Math Agent Module
==================

A comprehensive mathematical reasoning and computation agent for LLM-powered
problem solving. Integrates symbolic computation, numerical methods, and
step-by-step solution generation.

Categories:
-----------
- Core Agent: Math problem orchestration and routing
- Expression Parser: LaTeX/ASCII math parsing and normalization
- Symbolic Engine: Symbolic computation and simplification
- Equation Solver: Algebraic, differential, and system solvers
- Calculus Engine: Derivatives, integrals, limits, series
- Linear Algebra: Matrix operations, decompositions, vector spaces
- Statistics: Descriptive stats, probability, distributions, hypothesis testing
- Step Generator: Human-readable step-by-step solutions
- Verification: Solution validation and error checking

Integration Points:
-------------------
- AdvancedReasoning: Chain-of-thought for complex proofs
- KnowledgeGraph: Mathematical concept relationships
- RAGRetrieval: Math theorem and formula lookup
- Guardrails: Input validation and output verification
"""

# Core agent
from .core import (
    MathAgentModule,
    MathProblem,
    MathSolution,
    ProblemType,
    DifficultyLevel,
    SolutionStatus,
    MathContext,
    MathAgentConfig,
    ComputationMode,
)

# Expression parsing
from .expression_parser import (
    ExpressionParser,
    MathExpression,
    ParsedExpression,
    TokenType,
    Token,
    ExpressionTree,
    normalize_expression,
    latex_to_sympy,
    sympy_to_latex,
)

# Symbolic computation
from .symbolic import (
    SymbolicEngine,
    Symbol,
    Expression,
    Simplification,
    Substitution,
    PolynomialOps,
    RationalOps,
    TrigSimplify,
)

# Equation solving
from .solver import (
    EquationSolver,
    Equation,
    Solution,
    SolverMethod,
    PolynomialSolver,
    SystemSolver,
    InequalitySolver,
    ODESolver,
)

# Calculus
from .calculus import (
    CalculusEngine,
    Derivative,
    Integral,
    Limit,
    Series,
    TaylorExpansion,
    FourierSeries,
    MultivarCalculus,
)

# Linear algebra
from .linear_algebra import (
    LinearAlgebraEngine,
    Matrix,
    Vector,
    MatrixDecomposition,
    EigenSystem,
    VectorSpace,
    LinearTransformation,
    OrthogonalOps,
)

# Statistics and probability
from .statistics import (
    StatisticsEngine,
    DescriptiveStats,
    Distribution,
    HypothesisTest,
    Regression,
    Correlation,
    BayesianInference,
    SamplingMethods,
)

# Step-by-step generation
from .step_generator import (
    StepGenerator,
    SolutionStep,
    StepType,
    Justification,
    ProofStep,
    WorkingOut,
    ExplanationLevel,
)

# Verification
from .verification import (
    MathVerifier,
    VerificationResult,
    ErrorType,
    SolutionCheck,
    DimensionalAnalysis,
    BoundaryCheck,
    ConsistencyCheck,
)

# Abstract Algebra
from .algebra import (
    AlgebraEngine,
    AlgebraicStructure,
    AlgebraicAxiom,
    StructureType,
    BinaryOperation,
    AlgebraicElement,
    Group,
    CyclicGroup,
    SymmetricGroup,
    Ring,
    IntegerModRing,
    Field,
    FiniteField,
    Polynomial,
    PolynomialRing,
    Homomorphism,
    GaloisAnalyzer,
    is_prime,
    euler_totient,
    chinese_remainder_theorem,
    extended_gcd,
)

# Algebraic Topology
from .topology import (
    TopologyEngine,
    Space,
    TopologicalSpace,
    ContinuousMap,
    Homotopy,
    HomotopyType,
    HomotopyClass,
    Loop,
    FundamentalGroup,
    ChainGroup,
    BoundaryOperator,
    ChainComplex,
    HomologyGroup,
    EulerCharacteristic,
    SimplexComplex,
)

__all__ = [
    # Core (8 exports)
    'MathAgentModule',
    'MathProblem',
    'MathSolution',
    'ProblemType',
    'DifficultyLevel',
    'SolutionStatus',
    'MathContext',
    'MathAgentConfig',
    
    # Expression Parser (8 exports)
    'ExpressionParser',
    'MathExpression',
    'ParsedExpression',
    'TokenType',
    'ExpressionTree',
    'normalize_expression',
    'latex_to_sympy',
    'sympy_to_latex',
    
    # Symbolic (8 exports)
    'SymbolicEngine',
    'Symbol',
    'Expression',
    'Simplification',
    'Substitution',
    'PolynomialOps',
    'RationalOps',
    'TrigSimplify',
    
    # Solver (8 exports)
    'EquationSolver',
    'Equation',
    'Solution',
    'SolverMethod',
    'PolynomialSolver',
    'SystemSolver',
    'InequalitySolver',
    'ODESolver',
    
    # Calculus (8 exports)
    'CalculusEngine',
    'Derivative',
    'Integral',
    'Limit',
    'Series',
    'TaylorExpansion',
    'FourierSeries',
    'MultivarCalculus',
    
    # Linear Algebra (8 exports)
    'LinearAlgebraEngine',
    'Matrix',
    'Vector',
    'MatrixDecomposition',
    'EigenSystem',
    'VectorSpace',
    'LinearTransformation',
    'OrthogonalOps',
    
    # Statistics (8 exports)
    'StatisticsEngine',
    'DescriptiveStats',
    'Distribution',
    'HypothesisTest',
    'Regression',
    'Correlation',
    'BayesianInference',
    'SamplingMethods',
    
    # Step Generator (7 exports)
    'StepGenerator',
    'SolutionStep',
    'StepType',
    'Justification',
    'ProofStep',
    'WorkingOut',
    'ExplanationLevel',
    
    # Verification (7 exports)
    'MathVerifier',
    'VerificationResult',
    'ErrorType',
    'SolutionCheck',
    'DimensionalAnalysis',
    'BoundaryCheck',
    'ConsistencyCheck',
    
    # Abstract Algebra (18 exports)
    'AlgebraEngine',
    'AlgebraicStructure',
    'AlgebraicAxiom',
    'StructureType',
    'BinaryOperation',
    'AlgebraicElement',
    'Group',
    'CyclicGroup',
    'SymmetricGroup',
    'Ring',
    'IntegerModRing',
    'Field',
    'FiniteField',
    'Polynomial',
    'PolynomialRing',
    'Homomorphism',
    'GaloisAnalyzer',
    'is_prime',
    'euler_totient',
    'chinese_remainder_theorem',
    'extended_gcd',
    
    # Algebraic Topology (14 exports)
    'TopologyEngine',
    'Space',
    'TopologicalSpace',
    'ContinuousMap',
    'Homotopy',
    'HomotopyType',
    'HomotopyClass',
    'Loop',
    'FundamentalGroup',
    'ChainGroup',
    'BoundaryOperator',
    'ChainComplex',
    'HomologyGroup',
    'EulerCharacteristic',
    'SimplexComplex',
]
