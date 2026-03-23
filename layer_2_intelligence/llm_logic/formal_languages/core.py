"""
Core Formal Language Concepts
==============================

Alphabets, words, languages, and grammars.
"""

from typing import Dict, List, Set, Optional, Tuple, Callable, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


@dataclass
class Alphabet:
    """
    Alphabet Σ
    
    Finite set of symbols
    """
    
    alphabet_id: str
    
    # Symbols in alphabet
    symbols: Set[str] = field(default_factory=set)
    
    def __post_init__(self):
        if not self.alphabet_id:
            self.alphabet_id = f"alphabet_{uuid.uuid4().hex[:8]}"
    
    def add_symbol(self, symbol: str):
        """Add symbol to alphabet"""
        self.symbols.add(symbol)
    
    def cardinality(self) -> int:
        """
        |Σ| - size of alphabet
        """
        return len(self.symbols)
    
    def contains(self, symbol: str) -> bool:
        """Check if symbol in alphabet"""
        return symbol in self.symbols


@dataclass
class Word:
    """
    Word (string) w ∈ Σ*
    
    Finite sequence of symbols
    """
    
    word_id: str
    
    # Sequence of symbols
    symbols: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.word_id:
            self.word_id = f"word_{uuid.uuid4().hex[:8]}"
    
    def length(self) -> int:
        """
        |w| - length of word
        """
        return len(self.symbols)
    
    def is_empty(self) -> bool:
        """
        Check if ε (empty word)
        """
        return len(self.symbols) == 0
    
    def concatenate(self, other: 'Word') -> 'Word':
        """
        Concatenation w₁w₂
        """
        return Word(
            word_id="",
            symbols=self.symbols + other.symbols
        )
    
    def prefix(self, k: int) -> 'Word':
        """
        First k symbols
        """
        return Word(
            word_id="",
            symbols=self.symbols[:k]
        )
    
    def suffix(self, k: int) -> 'Word':
        """
        Last k symbols
        """
        return Word(
            word_id="",
            symbols=self.symbols[-k:] if k > 0 else []
        )
    
    def __str__(self) -> str:
        """String representation"""
        return ''.join(self.symbols) if self.symbols else 'ε'


@dataclass
class Language:
    """
    Language L ⊆ Σ*
    
    Set of words over alphabet
    """
    
    language_id: str
    name: str
    
    # Alphabet
    alphabet: Optional[Alphabet] = None
    
    # Words in language (if finite)
    words: Optional[Set[Word]] = None
    
    # Membership predicate (if computable)
    membership: Optional[Callable[[Word], bool]] = None
    
    def __post_init__(self):
        if not self.language_id:
            self.language_id = f"language_{uuid.uuid4().hex[:8]}"
    
    def contains(self, word: Word) -> bool:
        """
        Check if w ∈ L
        """
        if self.words is not None:
            return word in self.words
        elif self.membership is not None:
            return self.membership(word)
        return False
    
    def is_finite(self) -> bool:
        """
        Check if L is finite
        """
        return self.words is not None and len(self.words) < float('inf')
    
    def union(self, other: 'Language') -> 'Language':
        """
        L₁ ∪ L₂
        """
        return Language(
            language_id="",
            name=f"{self.name} ∪ {other.name}",
            alphabet=self.alphabet
        )
    
    def intersection(self, other: 'Language') -> 'Language':
        """
        L₁ ∩ L₂
        """
        return Language(
            language_id="",
            name=f"{self.name} ∩ {other.name}",
            alphabet=self.alphabet
        )
    
    def complement(self) -> 'Language':
        """
        L̄ = Σ* \ L
        """
        return Language(
            language_id="",
            name=f"¬{self.name}",
            alphabet=self.alphabet
        )
    
    def concatenation(self, other: 'Language') -> 'Language':
        """
        L₁L₂ = {w₁w₂ : w₁ ∈ L₁, w₂ ∈ L₂}
        """
        return Language(
            language_id="",
            name=f"{self.name}{other.name}",
            alphabet=self.alphabet
        )
    
    def kleene_star(self) -> 'Language':
        """
        L* = {ε} ∪ L ∪ LL ∪ LLL ∪ ...
        """
        return Language(
            language_id="",
            name=f"{self.name}*",
            alphabet=self.alphabet
        )


@dataclass
class ProductionRule:
    """
    Production rule α → β
    
    Grammar rewriting rule
    """
    
    rule_id: str
    
    # Left-hand side
    lhs: List[str] = field(default_factory=list)
    
    # Right-hand side
    rhs: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if not self.rule_id:
            self.rule_id = f"rule_{uuid.uuid4().hex[:8]}"
    
    def __str__(self) -> str:
        """String representation"""
        left = ''.join(self.lhs)
        right = ''.join(self.rhs) if self.rhs else 'ε'
        return f"{left} → {right}"


@dataclass
class Grammar:
    """
    Formal grammar G = (V, Σ, R, S)
    
    V: variables (nonterminals)
    Σ: alphabet (terminals)
    R: production rules
    S: start symbol
    """
    
    grammar_id: str
    name: str
    
    # Variables (nonterminals)
    variables: Set[str] = field(default_factory=set)
    
    # Terminals
    terminals: Set[str] = field(default_factory=set)
    
    # Production rules
    rules: List[ProductionRule] = field(default_factory=list)
    
    # Start symbol
    start_symbol: str = "S"
    
    def __post_init__(self):
        if not self.grammar_id:
            self.grammar_id = f"grammar_{uuid.uuid4().hex[:8]}"
    
    def add_rule(self, lhs: List[str], rhs: List[str]):
        """Add production rule"""
        rule = ProductionRule(
            rule_id="",
            lhs=lhs,
            rhs=rhs
        )
        self.rules.append(rule)
    
    def derives(self, word: Word) -> bool:
        """
        Check if S ⇒* w
        """
        return False  # Simplified
    
    def language(self) -> Language:
        """
        L(G) = {w ∈ Σ* : S ⇒* w}
        """
        return Language(
            language_id="",
            name=f"L({self.name})",
            alphabet=Alphabet(
                alphabet_id="",
                symbols=self.terminals
            )
        )


class ChomskyType(Enum):
    """Chomsky hierarchy types"""
    TYPE_0 = 0  # Recursively enumerable
    TYPE_1 = 1  # Context-sensitive
    TYPE_2 = 2  # Context-free
    TYPE_3 = 3  # Regular


@dataclass
class ChomskyHierarchy:
    """
    Chomsky hierarchy of languages
    
    Type 3 ⊊ Type 2 ⊊ Type 1 ⊊ Type 0
    """
    
    hierarchy_id: str
    
    def __post_init__(self):
        if not self.hierarchy_id:
            self.hierarchy_id = f"chomsky_{uuid.uuid4().hex[:8]}"
    
    def type_3_regular(self) -> str:
        """
        Type 3: Regular languages
        
        A → aB or A → a
        """
        return "Type 3: Regular (A → aB, A → a)"
    
    def type_2_context_free(self) -> str:
        """
        Type 2: Context-free languages
        
        A → α (single variable on left)
        """
        return "Type 2: Context-free (A → α)"
    
    def type_1_context_sensitive(self) -> str:
        """
        Type 1: Context-sensitive languages
        
        αAβ → αγβ (|γ| ≥ 1)
        """
        return "Type 1: Context-sensitive (non-contracting)"
    
    def type_0_recursively_enumerable(self) -> str:
        """
        Type 0: Recursively enumerable
        
        α → β (arbitrary rules)
        """
        return "Type 0: Recursively enumerable (unrestricted)"
    
    def hierarchy(self) -> List[str]:
        """
        Strict containment hierarchy
        """
        return [
            "REG (Type 3) - Regular",
            "CFL (Type 2) - Context-free",
            "CSL (Type 1) - Context-sensitive",
            "RE (Type 0) - Recursively enumerable",
        ]


@dataclass
class FormalLanguagesModule:
    """
    Formal Languages and Automata Theory Module
    
    Study of languages and computational models
    """
    
    module_id: str
    
    # Alphabets
    alphabets: Dict[str, Alphabet] = field(default_factory=dict)
    
    # Languages
    languages: Dict[str, Language] = field(default_factory=dict)
    
    # Grammars
    grammars: Dict[str, Grammar] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.module_id:
            self.module_id = f"formal_lang_{uuid.uuid4().hex[:8]}"
    
    def create_alphabet(self, symbols: Set[str]) -> Alphabet:
        """Create alphabet"""
        alpha = Alphabet(
            alphabet_id="",
            symbols=symbols
        )
        return alpha
    
    def create_language(
        self,
        name: str,
        alphabet: Alphabet
    ) -> Language:
        """Create language"""
        lang = Language(
            language_id="",
            name=name,
            alphabet=alphabet
        )
        self.languages[name] = lang
        return lang
    
    def create_grammar(
        self,
        name: str,
        variables: Set[str],
        terminals: Set[str],
        start: str = "S"
    ) -> Grammar:
        """Create grammar"""
        gram = Grammar(
            grammar_id="",
            name=name,
            variables=variables,
            terminals=terminals,
            start_symbol=start
        )
        self.grammars[name] = gram
        return gram
    
    def statistics(self) -> Dict[str, int]:
        """Module statistics"""
        return {
            'alphabets': len(self.alphabets),
            'languages': len(self.languages),
            'grammars': len(self.grammars),
        }


__all__ = [
    'FormalLanguagesModule',
    'Alphabet',
    'Language',
    'Word',
    'Grammar',
    'ProductionRule',
    'ChomskyHierarchy',
]
