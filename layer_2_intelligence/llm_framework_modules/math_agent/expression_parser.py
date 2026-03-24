"""
Expression Parser
==================

Parse, tokenize, and normalize mathematical expressions from various formats
including LaTeX, ASCII math, and natural language.

Features:
- LaTeX parsing and conversion
- Tokenization and AST generation
- Expression normalization
- Variable extraction
- Operator precedence handling
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, Union
import re


class TokenType(Enum):
    """Types of tokens in mathematical expressions"""
    NUMBER = "number"
    VARIABLE = "variable"
    OPERATOR = "operator"
    FUNCTION = "function"
    LPAREN = "lparen"
    RPAREN = "rparen"
    LBRACKET = "lbracket"
    RBRACKET = "rbracket"
    LBRACE = "lbrace"
    RBRACE = "rbrace"
    COMMA = "comma"
    EQUALS = "equals"
    COMPARISON = "comparison"
    SUBSCRIPT = "subscript"
    SUPERSCRIPT = "superscript"
    SPECIAL = "special"
    WHITESPACE = "whitespace"
    EOF = "eof"
    UNKNOWN = "unknown"


@dataclass
class Token:
    """Single token from expression parsing"""
    type: TokenType
    value: str
    position: int
    
    def __repr__(self) -> str:
        return f"Token({self.type.value}, '{self.value}')"


@dataclass
class MathExpression:
    """Represents a parsed mathematical expression"""
    raw: str
    normalized: str
    tokens: List[Token]
    variables: List[str]
    functions: List[str]
    operators: List[str]
    is_equation: bool = False
    is_inequality: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'raw': self.raw,
            'normalized': self.normalized,
            'variables': self.variables,
            'functions': self.functions,
            'is_equation': self.is_equation,
            'is_inequality': self.is_inequality
        }


@dataclass
class ParsedExpression:
    """Result of full expression parsing"""
    expression: MathExpression
    tree: Optional['ExpressionTree'] = None
    latex: str = ""
    sympy_form: str = ""
    errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'expression': self.expression.to_dict(),
            'latex': self.latex,
            'sympy_form': self.sympy_form,
            'errors': self.errors
        }


@dataclass
class ExpressionTree:
    """AST node for mathematical expressions"""
    node_type: str
    value: Any
    children: List['ExpressionTree'] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.node_type,
            'value': self.value,
            'children': [c.to_dict() for c in self.children]
        }
    
    def __repr__(self) -> str:
        if self.children:
            return f"{self.node_type}({self.value}, {self.children})"
        return f"{self.node_type}({self.value})"


class ExpressionParser:
    """
    Parser for mathematical expressions.
    
    Handles:
    - Standard algebraic notation
    - LaTeX input
    - Natural language numbers
    - Various operator formats
    
    Usage:
        parser = ExpressionParser()
        result = parser.parse("x^2 + 2x + 1 = 0")
        print(result.expression.variables)  # ['x']
    """
    
    def __init__(self):
        # Operator patterns
        self.operators = {
            '+': 'add', '-': 'subtract', '*': 'multiply', '/': 'divide',
            '^': 'power', '**': 'power', '×': 'multiply', '÷': 'divide',
            '·': 'multiply', '∗': 'multiply'
        }
        
        # Function patterns
        self.functions = {
            'sin', 'cos', 'tan', 'sec', 'csc', 'cot',
            'arcsin', 'arccos', 'arctan', 'asin', 'acos', 'atan',
            'sinh', 'cosh', 'tanh',
            'log', 'ln', 'exp', 'sqrt', 'abs',
            'floor', 'ceil', 'round',
            'max', 'min', 'sum', 'prod',
            'lim', 'int', 'diff', 'partial'
        }
        
        # LaTeX command mappings
        self.latex_commands = {
            r'\frac': 'fraction',
            r'\sqrt': 'sqrt',
            r'\sin': 'sin',
            r'\cos': 'cos',
            r'\tan': 'tan',
            r'\log': 'log',
            r'\ln': 'ln',
            r'\exp': 'exp',
            r'\lim': 'limit',
            r'\int': 'integral',
            r'\sum': 'sum',
            r'\prod': 'product',
            r'\alpha': 'α',
            r'\beta': 'β',
            r'\gamma': 'γ',
            r'\delta': 'δ',
            r'\theta': 'θ',
            r'\lambda': 'λ',
            r'\pi': 'π',
            r'\infty': '∞',
            r'\cdot': '*',
            r'\times': '*',
            r'\div': '/',
            r'\pm': '±',
            r'\leq': '≤',
            r'\geq': '≥',
            r'\neq': '≠',
            r'\approx': '≈',
        }
        
        # Greek letters
        self.greek_letters = {
            'alpha', 'beta', 'gamma', 'delta', 'epsilon', 'zeta',
            'eta', 'theta', 'iota', 'kappa', 'lambda', 'mu',
            'nu', 'xi', 'pi', 'rho', 'sigma', 'tau',
            'upsilon', 'phi', 'chi', 'psi', 'omega'
        }
        
        # Comparison operators
        self.comparisons = {'=', '==', '<', '>', '<=', '>=', '≤', '≥', '≠', '!='}
    
    def tokenize(self, expression: str) -> List[Token]:
        """
        Tokenize a mathematical expression.
        
        Args:
            expression: The expression string
            
        Returns:
            List of Token objects
        """
        tokens = []
        pos = 0
        expr = expression.strip()
        
        while pos < len(expr):
            # Skip whitespace
            if expr[pos].isspace():
                pos += 1
                continue
            
            # Numbers (including decimals and scientific notation)
            if expr[pos].isdigit() or (expr[pos] == '.' and pos + 1 < len(expr) and expr[pos + 1].isdigit()):
                match = re.match(r'\d+\.?\d*(?:[eE][+-]?\d+)?', expr[pos:])
                if match:
                    tokens.append(Token(TokenType.NUMBER, match.group(), pos))
                    pos += len(match.group())
                    continue
            
            # Variables and functions
            if expr[pos].isalpha() or expr[pos] == '_':
                match = re.match(r'[a-zA-Z_][a-zA-Z0-9_]*', expr[pos:])
                if match:
                    word = match.group()
                    if word.lower() in self.functions:
                        tokens.append(Token(TokenType.FUNCTION, word, pos))
                    else:
                        tokens.append(Token(TokenType.VARIABLE, word, pos))
                    pos += len(word)
                    continue
            
            # Multi-character operators
            if pos + 1 < len(expr):
                two_char = expr[pos:pos + 2]
                if two_char in ('**', '<=', '>=', '!=', '=='):
                    if two_char in self.comparisons:
                        tokens.append(Token(TokenType.COMPARISON, two_char, pos))
                    else:
                        tokens.append(Token(TokenType.OPERATOR, two_char, pos))
                    pos += 2
                    continue
            
            # Single character tokens
            char = expr[pos]
            
            if char in self.operators:
                tokens.append(Token(TokenType.OPERATOR, char, pos))
            elif char == '(':
                tokens.append(Token(TokenType.LPAREN, char, pos))
            elif char == ')':
                tokens.append(Token(TokenType.RPAREN, char, pos))
            elif char == '[':
                tokens.append(Token(TokenType.LBRACKET, char, pos))
            elif char == ']':
                tokens.append(Token(TokenType.RBRACKET, char, pos))
            elif char == '{':
                tokens.append(Token(TokenType.LBRACE, char, pos))
            elif char == '}':
                tokens.append(Token(TokenType.RBRACE, char, pos))
            elif char == ',':
                tokens.append(Token(TokenType.COMMA, char, pos))
            elif char in self.comparisons:
                tokens.append(Token(TokenType.COMPARISON, char, pos))
            elif char == '_':
                tokens.append(Token(TokenType.SUBSCRIPT, char, pos))
            elif char == '^':
                tokens.append(Token(TokenType.SUPERSCRIPT, char, pos))
            else:
                tokens.append(Token(TokenType.UNKNOWN, char, pos))
            
            pos += 1
        
        tokens.append(Token(TokenType.EOF, '', pos))
        return tokens
    
    def normalize(self, expression: str) -> str:
        """
        Normalize a mathematical expression to a standard form.
        
        Args:
            expression: Raw expression string
            
        Returns:
            Normalized expression
        """
        result = expression
        
        # Convert LaTeX commands
        result = self.convert_latex(result)
        
        # Standardize operators
        result = result.replace('×', '*')
        result = result.replace('÷', '/')
        result = result.replace('·', '*')
        result = result.replace('**', '^')
        
        # Handle implicit multiplication (2x -> 2*x)
        result = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', result)
        result = re.sub(r'(\))(\()', r'\1*\2', result)
        result = re.sub(r'(\d)(\()', r'\1*\2', result)
        result = re.sub(r'(\))([a-zA-Z])', r'\1*\2', result)
        
        # Clean up whitespace
        result = ' '.join(result.split())
        
        return result
    
    def convert_latex(self, latex: str) -> str:
        """
        Convert LaTeX notation to standard form.
        
        Args:
            latex: LaTeX expression string
            
        Returns:
            Converted expression
        """
        result = latex
        
        # Simple command replacements
        for cmd, replacement in self.latex_commands.items():
            result = result.replace(cmd, replacement)
        
        # Handle fractions: \frac{a}{b} -> (a)/(b)
        frac_pattern = r'fraction\s*\{([^}]*)\}\s*\{([^}]*)\}'
        while re.search(frac_pattern, result):
            result = re.sub(frac_pattern, r'((\1)/(\2))', result)
        
        # Handle sqrt: sqrt{x} -> sqrt(x)
        sqrt_pattern = r'sqrt\s*\{([^}]*)\}'
        result = re.sub(sqrt_pattern, r'sqrt(\1)', result)
        
        # Handle nth roots: sqrt[n]{x} -> (x)^(1/n)
        nroot_pattern = r'sqrt\s*\[([^\]]*)\]\s*\{([^}]*)\}'
        result = re.sub(nroot_pattern, r'((\2))^(1/(\1))', result)
        
        # Remove remaining braces
        result = result.replace('{', '(').replace('}', ')')
        
        return result
    
    def extract_variables(self, tokens: List[Token]) -> List[str]:
        """Extract variable names from tokens"""
        variables = []
        for token in tokens:
            if token.type == TokenType.VARIABLE:
                if token.value not in variables:
                    variables.append(token.value)
        return sorted(variables)
    
    def extract_functions(self, tokens: List[Token]) -> List[str]:
        """Extract function names from tokens"""
        functions = []
        for token in tokens:
            if token.type == TokenType.FUNCTION:
                if token.value not in functions:
                    functions.append(token.value)
        return sorted(functions)
    
    def extract_operators(self, tokens: List[Token]) -> List[str]:
        """Extract operators from tokens"""
        operators = []
        for token in tokens:
            if token.type == TokenType.OPERATOR:
                if token.value not in operators:
                    operators.append(token.value)
        return operators
    
    def parse(self, expression: str) -> ParsedExpression:
        """
        Parse a mathematical expression fully.
        
        Args:
            expression: The expression to parse
            
        Returns:
            ParsedExpression with full analysis
        """
        errors = []
        
        try:
            # Normalize the expression
            normalized = self.normalize(expression)
            
            # Tokenize
            tokens = self.tokenize(normalized)
            
            # Extract components
            variables = self.extract_variables(tokens)
            functions = self.extract_functions(tokens)
            operators = self.extract_operators(tokens)
            
            # Check for equation/inequality
            is_equation = any(t.type == TokenType.COMPARISON and t.value in ('=', '==') for t in tokens)
            is_inequality = any(t.type == TokenType.COMPARISON and t.value in ('<', '>', '<=', '>=', '≤', '≥') for t in tokens)
            
            math_expr = MathExpression(
                raw=expression,
                normalized=normalized,
                tokens=tokens,
                variables=variables,
                functions=functions,
                operators=operators,
                is_equation=is_equation,
                is_inequality=is_inequality
            )
            
            # Build expression tree (simplified)
            tree = self._build_tree(tokens)
            
            # Generate LaTeX output
            latex = self._to_latex(normalized)
            
            # Generate SymPy form
            sympy_form = self._to_sympy(normalized)
            
            return ParsedExpression(
                expression=math_expr,
                tree=tree,
                latex=latex,
                sympy_form=sympy_form,
                errors=errors
            )
            
        except Exception as e:
            errors.append(str(e))
            return ParsedExpression(
                expression=MathExpression(
                    raw=expression,
                    normalized=expression,
                    tokens=[],
                    variables=[],
                    functions=[],
                    operators=[]
                ),
                errors=errors
            )
    
    def _build_tree(self, tokens: List[Token]) -> Optional[ExpressionTree]:
        """Build an expression tree from tokens (simplified implementation)"""
        # This is a simplified version - full implementation would use
        # proper operator precedence parsing (Shunting-yard algorithm)
        
        if not tokens or tokens[0].type == TokenType.EOF:
            return None
        
        # Simple tree for now
        return ExpressionTree(
            node_type="expression",
            value=tokens[0].value if tokens else "",
            children=[]
        )
    
    def _to_latex(self, normalized: str) -> str:
        """Convert normalized expression to LaTeX"""
        result = normalized
        
        # Convert operators
        result = result.replace('*', r' \cdot ')
        result = result.replace('>=', r' \geq ')
        result = result.replace('<=', r' \leq ')
        result = result.replace('!=', r' \neq ')
        
        # Convert functions
        for func in self.functions:
            result = re.sub(rf'\b{func}\b', rf'\\{func}', result)
        
        # Convert powers
        result = re.sub(r'\^(\d+)', r'^{\1}', result)
        result = re.sub(r'\^(\([^)]+\))', r'^{\1}', result)
        
        return result
    
    def _to_sympy(self, normalized: str) -> str:
        """Convert normalized expression to SymPy-compatible form"""
        result = normalized
        
        # Ensure proper multiplication
        result = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', result)
        
        # Convert power operator
        result = result.replace('^', '**')
        
        return result


def normalize_expression(expression: str) -> str:
    """Convenience function to normalize an expression"""
    parser = ExpressionParser()
    return parser.normalize(expression)


def latex_to_sympy(latex: str) -> str:
    """Convert LaTeX to SymPy-compatible form"""
    parser = ExpressionParser()
    converted = parser.convert_latex(latex)
    normalized = parser.normalize(converted)
    return parser._to_sympy(normalized)


def sympy_to_latex(sympy_expr: str) -> str:
    """Convert SymPy expression to LaTeX"""
    parser = ExpressionParser()
    return parser._to_latex(sympy_expr)
