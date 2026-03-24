"""
Step Generator
===============

Generate human-readable step-by-step solutions for mathematical problems.
Provides detailed explanations, justifications, and proof formatting.

Features:
- Solution step generation
- Multiple explanation levels
- Proof formatting
- Working out display
- Justification citations
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class StepType(Enum):
    """Types of solution steps"""
    GIVEN = "given"
    ASSUMPTION = "assumption"
    DEFINITION = "definition"
    SUBSTITUTION = "substitution"
    SIMPLIFICATION = "simplification"
    ALGEBRAIC = "algebraic"
    CALCULATION = "calculation"
    APPLICATION = "application"
    INFERENCE = "inference"
    CONCLUSION = "conclusion"
    VERIFICATION = "verification"


class ExplanationLevel(Enum):
    """Level of detail in explanations"""
    MINIMAL = "minimal"       # Just the key steps
    BRIEF = "brief"           # Short explanations
    STANDARD = "standard"     # Normal detail level
    DETAILED = "detailed"     # Thorough explanations
    TUTORIAL = "tutorial"     # Teaching mode with extra context


class JustificationType(Enum):
    """Types of mathematical justifications"""
    AXIOM = "axiom"
    DEFINITION = "definition"
    THEOREM = "theorem"
    LEMMA = "lemma"
    COROLLARY = "corollary"
    PROPERTY = "property"
    RULE = "rule"
    GIVEN = "given"
    PREVIOUS_STEP = "previous_step"


@dataclass
class Justification:
    """Mathematical justification for a step"""
    justification_type: JustificationType
    name: str
    description: str = ""
    reference: str = ""
    
    def __str__(self) -> str:
        if self.reference:
            return f"{self.name} ({self.reference})"
        return self.name
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.justification_type.value,
            'name': self.name,
            'description': self.description,
            'reference': self.reference
        }


@dataclass
class SolutionStep:
    """Single step in a solution"""
    step_number: int
    step_type: StepType
    description: str
    expression_before: str
    expression_after: str
    operation: str
    justification: Optional[Justification] = None
    substeps: List['SolutionStep'] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    is_key_step: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'step': self.step_number,
            'type': self.step_type.value,
            'description': self.description,
            'before': self.expression_before,
            'after': self.expression_after,
            'operation': self.operation,
            'justification': self.justification.to_dict() if self.justification else None,
            'substeps': [s.to_dict() for s in self.substeps],
            'notes': self.notes,
            'key_step': self.is_key_step
        }
    
    def to_string(self, indent: int = 0) -> str:
        """Format step as string"""
        prefix = "  " * indent
        marker = "★" if self.is_key_step else "•"
        
        lines = [f"{prefix}{marker} Step {self.step_number}: {self.description}"]
        lines.append(f"{prefix}    {self.expression_before}")
        lines.append(f"{prefix}  → {self.expression_after}")
        
        if self.justification:
            lines.append(f"{prefix}    ({self.justification})")
        
        for substep in self.substeps:
            lines.append(substep.to_string(indent + 1))
        
        return "\n".join(lines)


@dataclass
class ProofStep:
    """Step in a mathematical proof"""
    step_number: int
    statement: str
    justification: Justification
    depends_on: List[int] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'step': self.step_number,
            'statement': self.statement,
            'justification': self.justification.to_dict(),
            'depends_on': self.depends_on
        }
    
    def to_string(self) -> str:
        deps = f" [{', '.join(str(d) for d in self.depends_on)}]" if self.depends_on else ""
        return f"{self.step_number}. {self.statement} — {self.justification}{deps}"


@dataclass
class WorkingOut:
    """Scratch work and intermediate calculations"""
    title: str
    calculations: List[str]
    notes: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'title': self.title,
            'calculations': self.calculations,
            'notes': self.notes
        }
    
    def to_string(self) -> str:
        lines = [f"=== {self.title} ==="]
        lines.extend(self.calculations)
        if self.notes:
            lines.append("")
            lines.append("Notes:")
            lines.extend(f"  • {note}" for note in self.notes)
        return "\n".join(lines)


class StepGenerator:
    """
    Generate step-by-step solutions for mathematical problems.
    
    Provides human-readable explanations with varying levels of detail,
    proper mathematical justifications, and formatted output.
    
    Usage:
        generator = StepGenerator()
        steps = generator.generate_algebra_steps("x^2 - 4 = 0", "x")
        for step in steps:
            print(step.to_string())
    """
    
    def __init__(self, level: ExplanationLevel = ExplanationLevel.STANDARD):
        self.level = level
        
        # Common justifications
        self.common_justifications = {
            'distribute': Justification(
                JustificationType.PROPERTY,
                "Distributive Property",
                "a(b + c) = ab + ac"
            ),
            'commute': Justification(
                JustificationType.PROPERTY,
                "Commutative Property",
                "a + b = b + a, ab = ba"
            ),
            'associate': Justification(
                JustificationType.PROPERTY,
                "Associative Property",
                "(a + b) + c = a + (b + c)"
            ),
            'identity': Justification(
                JustificationType.PROPERTY,
                "Identity Property",
                "a + 0 = a, a × 1 = a"
            ),
            'inverse': Justification(
                JustificationType.PROPERTY,
                "Inverse Property",
                "a + (-a) = 0, a × (1/a) = 1"
            ),
            'zero_product': Justification(
                JustificationType.PROPERTY,
                "Zero Product Property",
                "If ab = 0, then a = 0 or b = 0"
            ),
            'quadratic_formula': Justification(
                JustificationType.THEOREM,
                "Quadratic Formula",
                "x = (-b ± √(b² - 4ac)) / 2a"
            ),
            'power_rule': Justification(
                JustificationType.RULE,
                "Power Rule",
                "d/dx[x^n] = nx^(n-1)"
            ),
            'chain_rule': Justification(
                JustificationType.RULE,
                "Chain Rule",
                "d/dx[f(g(x))] = f'(g(x)) × g'(x)"
            ),
            'product_rule': Justification(
                JustificationType.RULE,
                "Product Rule",
                "d/dx[f(x)g(x)] = f'(x)g(x) + f(x)g'(x)"
            ),
            'fundamental_calc': Justification(
                JustificationType.THEOREM,
                "Fundamental Theorem of Calculus",
                "∫[a,b] f(x)dx = F(b) - F(a)"
            ),
        }
    
    def set_level(self, level: ExplanationLevel) -> None:
        """Set explanation level"""
        self.level = level
    
    def generate_steps(
        self,
        problem_type: str,
        expression: str,
        result: str,
        **kwargs
    ) -> List[SolutionStep]:
        """
        Generate solution steps based on problem type.
        
        Args:
            problem_type: Type of problem ('algebra', 'calculus', etc.)
            expression: Original expression
            result: Final result
            **kwargs: Additional parameters
            
        Returns:
            List of SolutionStep objects
        """
        if problem_type == 'algebra':
            return self.generate_algebra_steps(expression, result, **kwargs)
        elif problem_type == 'calculus_derivative':
            return self.generate_derivative_steps(expression, result, **kwargs)
        elif problem_type == 'calculus_integral':
            return self.generate_integral_steps(expression, result, **kwargs)
        elif problem_type == 'equation':
            return self.generate_equation_steps(expression, result, **kwargs)
        else:
            return self._generate_generic_steps(expression, result)
    
    def generate_algebra_steps(
        self,
        expression: str,
        result: str,
        variable: str = 'x'
    ) -> List[SolutionStep]:
        """Generate steps for algebraic simplification"""
        steps = []
        
        # Step 1: Given
        steps.append(SolutionStep(
            step_number=1,
            step_type=StepType.GIVEN,
            description="Start with the given expression",
            expression_before="",
            expression_after=expression,
            operation="given",
            justification=Justification(JustificationType.GIVEN, "Given")
        ))
        
        # Step 2: Simplify (placeholder logic)
        if self.level in [ExplanationLevel.DETAILED, ExplanationLevel.TUTORIAL]:
            steps.append(SolutionStep(
                step_number=2,
                step_type=StepType.SIMPLIFICATION,
                description="Apply algebraic simplification rules",
                expression_before=expression,
                expression_after=result,
                operation="simplify",
                justification=self.common_justifications.get('distribute'),
                is_key_step=True
            ))
        else:
            steps.append(SolutionStep(
                step_number=2,
                step_type=StepType.SIMPLIFICATION,
                description="Simplify",
                expression_before=expression,
                expression_after=result,
                operation="simplify"
            ))
        
        return steps
    
    def generate_equation_steps(
        self,
        equation: str,
        solution: str,
        variable: str = 'x'
    ) -> List[SolutionStep]:
        """Generate steps for equation solving"""
        steps = []
        
        # Given
        steps.append(SolutionStep(
            step_number=1,
            step_type=StepType.GIVEN,
            description="Given equation",
            expression_before="",
            expression_after=equation,
            operation="given",
            justification=Justification(JustificationType.GIVEN, "Given equation")
        ))
        
        # Isolate variable (simplified)
        steps.append(SolutionStep(
            step_number=2,
            step_type=StepType.ALGEBRAIC,
            description=f"Isolate {variable}",
            expression_before=equation,
            expression_after=f"{variable} = ...",
            operation="isolate",
            notes=["Move terms containing variable to one side",
                   "Move constant terms to the other side"]
        ))
        
        # Solution
        steps.append(SolutionStep(
            step_number=3,
            step_type=StepType.CONCLUSION,
            description="Solution",
            expression_before=f"{variable} = ...",
            expression_after=solution,
            operation="solution",
            is_key_step=True
        ))
        
        return steps
    
    def generate_quadratic_steps(
        self,
        a: float,
        b: float,
        c: float,
        solutions: List[float]
    ) -> List[SolutionStep]:
        """Generate detailed steps for quadratic equation"""
        steps = []
        
        # Given
        equation = f"{a}x² + {b}x + {c} = 0"
        steps.append(SolutionStep(
            step_number=1,
            step_type=StepType.GIVEN,
            description="Given quadratic equation",
            expression_before="",
            expression_after=equation,
            operation="given"
        ))
        
        # Identify coefficients
        steps.append(SolutionStep(
            step_number=2,
            step_type=StepType.DEFINITION,
            description="Identify coefficients: a, b, c",
            expression_before=equation,
            expression_after=f"a = {a}, b = {b}, c = {c}",
            operation="identify"
        ))
        
        # Calculate discriminant
        disc = b*b - 4*a*c
        steps.append(SolutionStep(
            step_number=3,
            step_type=StepType.CALCULATION,
            description="Calculate the discriminant",
            expression_before="Δ = b² - 4ac",
            expression_after=f"Δ = ({b})² - 4({a})({c}) = {disc}",
            operation="discriminant",
            is_key_step=True
        ))
        
        # Apply quadratic formula
        steps.append(SolutionStep(
            step_number=4,
            step_type=StepType.APPLICATION,
            description="Apply the quadratic formula",
            expression_before="x = (-b ± √Δ) / 2a",
            expression_after=f"x = ({-b} ± √{disc}) / {2*a}",
            operation="quadratic_formula",
            justification=self.common_justifications['quadratic_formula']
        ))
        
        # Solutions
        if len(solutions) == 2:
            sol_str = f"x₁ = {solutions[0]}, x₂ = {solutions[1]}"
        elif len(solutions) == 1:
            sol_str = f"x = {solutions[0]} (double root)"
        else:
            sol_str = "No real solutions"
        
        steps.append(SolutionStep(
            step_number=5,
            step_type=StepType.CONCLUSION,
            description="Solutions",
            expression_before=f"x = ({-b} ± √{disc}) / {2*a}",
            expression_after=sol_str,
            operation="solution",
            is_key_step=True
        ))
        
        return steps
    
    def generate_derivative_steps(
        self,
        expression: str,
        derivative: str,
        variable: str = 'x'
    ) -> List[SolutionStep]:
        """Generate steps for differentiation"""
        steps = []
        
        # Given function
        steps.append(SolutionStep(
            step_number=1,
            step_type=StepType.GIVEN,
            description="Given function",
            expression_before="",
            expression_after=f"f({variable}) = {expression}",
            operation="given"
        ))
        
        # Apply differentiation
        steps.append(SolutionStep(
            step_number=2,
            step_type=StepType.APPLICATION,
            description="Apply differentiation rules",
            expression_before=f"f({variable}) = {expression}",
            expression_after=f"f'({variable}) = {derivative}",
            operation="differentiate",
            justification=self.common_justifications.get('power_rule'),
            is_key_step=True,
            notes=[
                "Use power rule for polynomial terms",
                "Use chain rule for composite functions",
                "Use product/quotient rules as needed"
            ] if self.level in [ExplanationLevel.DETAILED, ExplanationLevel.TUTORIAL] else []
        ))
        
        return steps
    
    def generate_integral_steps(
        self,
        expression: str,
        antiderivative: str,
        variable: str = 'x',
        is_definite: bool = False,
        lower: Optional[float] = None,
        upper: Optional[float] = None,
        value: Optional[float] = None
    ) -> List[SolutionStep]:
        """Generate steps for integration"""
        steps = []
        
        # Given integrand
        if is_definite:
            integral_notation = f"∫[{lower},{upper}] {expression} d{variable}"
        else:
            integral_notation = f"∫ {expression} d{variable}"
        
        steps.append(SolutionStep(
            step_number=1,
            step_type=StepType.GIVEN,
            description="Given integral",
            expression_before="",
            expression_after=integral_notation,
            operation="given"
        ))
        
        # Find antiderivative
        steps.append(SolutionStep(
            step_number=2,
            step_type=StepType.APPLICATION,
            description="Find antiderivative",
            expression_before=f"∫ {expression} d{variable}",
            expression_after=f"F({variable}) = {antiderivative}",
            operation="integrate",
            is_key_step=True
        ))
        
        if is_definite and value is not None:
            # Evaluate at bounds
            steps.append(SolutionStep(
                step_number=3,
                step_type=StepType.CALCULATION,
                description="Evaluate at bounds using Fundamental Theorem of Calculus",
                expression_before=f"[{antiderivative}]_{lower}^{upper}",
                expression_after=f"F({upper}) - F({lower}) = {value}",
                operation="evaluate",
                justification=self.common_justifications['fundamental_calc'],
                is_key_step=True
            ))
        else:
            # Add constant
            steps.append(SolutionStep(
                step_number=3,
                step_type=StepType.CONCLUSION,
                description="Add constant of integration",
                expression_before=f"F({variable}) = {antiderivative}",
                expression_after=f"{antiderivative} + C",
                operation="add_constant"
            ))
        
        return steps
    
    def generate_proof_steps(
        self,
        theorem: str,
        proof_type: str = "direct"
    ) -> List[ProofStep]:
        """Generate proof structure"""
        steps = []
        
        # Start with what we need to prove
        steps.append(ProofStep(
            step_number=1,
            statement=f"We aim to prove: {theorem}",
            justification=Justification(JustificationType.GIVEN, "Statement to prove")
        ))
        
        if proof_type == "contradiction":
            steps.append(ProofStep(
                step_number=2,
                statement="Assume the negation of the statement",
                justification=Justification(
                    JustificationType.RULE,
                    "Proof by contradiction",
                    "Assume ¬P and derive a contradiction"
                )
            ))
        elif proof_type == "induction":
            steps.append(ProofStep(
                step_number=2,
                statement="Base case: Verify for n = 1",
                justification=Justification(
                    JustificationType.RULE,
                    "Mathematical induction - base case"
                )
            ))
            steps.append(ProofStep(
                step_number=3,
                statement="Inductive hypothesis: Assume true for n = k",
                justification=Justification(
                    JustificationType.RULE,
                    "Mathematical induction - inductive hypothesis"
                )
            ))
            steps.append(ProofStep(
                step_number=4,
                statement="Inductive step: Prove for n = k + 1",
                justification=Justification(
                    JustificationType.RULE,
                    "Mathematical induction - inductive step"
                ),
                depends_on=[3]
            ))
        
        return steps
    
    def _generate_generic_steps(
        self,
        expression: str,
        result: str
    ) -> List[SolutionStep]:
        """Generate generic solution steps"""
        return [
            SolutionStep(
                step_number=1,
                step_type=StepType.GIVEN,
                description="Start",
                expression_before="",
                expression_after=expression,
                operation="given"
            ),
            SolutionStep(
                step_number=2,
                step_type=StepType.CALCULATION,
                description="Compute",
                expression_before=expression,
                expression_after=result,
                operation="compute",
                is_key_step=True
            )
        ]
    
    def format_steps(
        self,
        steps: List[SolutionStep],
        format_type: str = "text"
    ) -> str:
        """
        Format steps for output.
        
        Args:
            steps: List of solution steps
            format_type: 'text', 'latex', or 'markdown'
        """
        if format_type == "text":
            return self._format_text(steps)
        elif format_type == "markdown":
            return self._format_markdown(steps)
        elif format_type == "latex":
            return self._format_latex(steps)
        else:
            return self._format_text(steps)
    
    def _format_text(self, steps: List[SolutionStep]) -> str:
        """Format as plain text"""
        lines = ["=" * 50, "SOLUTION", "=" * 50, ""]
        
        for step in steps:
            lines.append(step.to_string())
            lines.append("")
        
        return "\n".join(lines)
    
    def _format_markdown(self, steps: List[SolutionStep]) -> str:
        """Format as Markdown"""
        lines = ["## Solution", ""]
        
        for step in steps:
            marker = "**★**" if step.is_key_step else ""
            lines.append(f"### Step {step.step_number}: {step.description} {marker}")
            
            if step.expression_before:
                lines.append(f"- Before: `{step.expression_before}`")
            lines.append(f"- After: `{step.expression_after}`")
            
            if step.justification:
                lines.append(f"- *{step.justification}*")
            
            for note in step.notes:
                lines.append(f"  - {note}")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def _format_latex(self, steps: List[SolutionStep]) -> str:
        """Format as LaTeX"""
        lines = [
            r"\begin{solution}",
            ""
        ]
        
        for step in steps:
            lines.append(rf"\textbf{{Step {step.step_number}:}} {step.description}")
            lines.append(r"\begin{align*}")
            
            if step.expression_before:
                lines.append(rf"  {step.expression_before} &\to")
            lines.append(rf"  {step.expression_after}")
            
            lines.append(r"\end{align*}")
            
            if step.justification:
                lines.append(rf"\textit{{({step.justification})}}")
            
            lines.append("")
        
        lines.append(r"\end{solution}")
        
        return "\n".join(lines)
    
    def create_working_out(
        self,
        title: str,
        calculations: List[str],
        notes: Optional[List[str]] = None
    ) -> WorkingOut:
        """Create working out section"""
        return WorkingOut(
            title=title,
            calculations=calculations,
            notes=notes or []
        )
