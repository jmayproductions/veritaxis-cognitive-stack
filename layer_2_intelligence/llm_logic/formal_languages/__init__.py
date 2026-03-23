"""
Module 79: Formal Languages and Automata Theory
================================================

Regular languages, context-free grammars, Turing machines.
"""

from .core import (
    FormalLanguagesModule,
    Alphabet,
    Language,
    Word,
    Grammar,
    ProductionRule,
    ChomskyHierarchy,
)

from .finite_automata import (
    FiniteAutomaton,
    DFA,
    NFA,
    NFAWithEpsilon,
    RegularExpression,
    KleeneStar,
)

from .regular_languages import (
    RegularLanguage,
    PumpingLemma,
    ClosureProperties,
    MinimizationAlgorithm,
    MyrhillNerodeTheorem,
    RegularGrammar,
)

from .context_free import (
    ContextFreeGrammar,
    PushdownAutomaton,
    ContextFreeLanguage,
    CFGPumpingLemma,
    ChomskyNormalForm,
    GreibachNormalForm,
)

from .turing_machines import (
    TuringMachine,
    MultiTapeTuringMachine,
    NondeterministicTuringMachine,
    UniversalTuringMachine,
    ChurchTuringThesis,
    HaltingProblem,
)

from .decidability import (
    DecidableLanguage,
    RecursivelyEnumerableLanguage,
    UndecidableProblem,
    RicesTheorem,
    ReductionBetweenProblems,
    DiagonalizationArgument,
)

__all__ = [
    # Core
    'FormalLanguagesModule',
    'Alphabet',
    'Language',
    'Word',
    'Grammar',
    'ProductionRule',
    'ChomskyHierarchy',
    # Finite Automata
    'FiniteAutomaton',
    'DFA',
    'NFA',
    'NFAWithEpsilon',
    'RegularExpression',
    'KleeneStar',
    # Regular Languages
    'RegularLanguage',
    'PumpingLemma',
    'ClosureProperties',
    'MinimizationAlgorithm',
    'MyrhillNerodeTheorem',
    'RegularGrammar',
    # Context-Free
    'ContextFreeGrammar',
    'PushdownAutomaton',
    'ContextFreeLanguage',
    'CFGPumpingLemma',
    'ChomskyNormalForm',
    'GreibachNormalForm',
    # Turing Machines
    'TuringMachine',
    'MultiTapeTuringMachine',
    'NondeterministicTuringMachine',
    'UniversalTuringMachine',
    'ChurchTuringThesis',
    'HaltingProblem',
    # Decidability
    'DecidableLanguage',
    'RecursivelyEnumerableLanguage',
    'UndecidableProblem',
    'RicesTheorem',
    'ReductionBetweenProblems',
    'DiagonalizationArgument',
]
