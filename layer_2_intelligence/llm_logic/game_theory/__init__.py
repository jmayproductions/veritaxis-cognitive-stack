"""
Module 80: Game Theory
======================

Strategic interactions, Nash equilibria, and mechanism design.
"""

from .core import (
    GameTheoryModule,
    Game,
    Player,
    Strategy,
    StrategyProfile,
    Payoff,
    Utility,
)

from .normal_form import (
    NormalFormGame,
    PureStrategy,
    MixedStrategy,
    DominantStrategy,
    NashEquilibrium,
    BestResponse,
)

from .extensive_form import (
    ExtensiveFormGame,
    GameTree,
    InformationSet,
    SubgamePerfectEquilibrium,
    BackwardInduction,
    SequentialRationality,
)

from .cooperative import (
    CooperativeGame,
    Coalition,
    CharacteristicFunction,
    ShapleyValue,
    Core,
    NucleolusSolution,
)

from .evolutionary import (
    EvolutionaryGame,
    EvolutionaryStableStrategy,
    ReplicatorDynamics,
    HawkDoveGame,
    FitnessLandscape,
    PopulationDynamics,
)

from .mechanism_design import (
    MechanismDesign,
    SocialChoiceFunction,
    VickreyAuction,
    IncentiveCompatibility,
    RevelationPrinciple,
    VCGMechanism,
)

__all__ = [
    # Core
    'GameTheoryModule',
    'Game',
    'Player',
    'Strategy',
    'StrategyProfile',
    'Payoff',
    'Utility',
    # Normal Form
    'NormalFormGame',
    'PureStrategy',
    'MixedStrategy',
    'DominantStrategy',
    'NashEquilibrium',
    'BestResponse',
    # Extensive Form
    'ExtensiveFormGame',
    'GameTree',
    'InformationSet',
    'SubgamePerfectEquilibrium',
    'BackwardInduction',
    'SequentialRationality',
    # Cooperative
    'CooperativeGame',
    'Coalition',
    'CharacteristicFunction',
    'ShapleyValue',
    'Core',
    'NucleolusSolution',
    # Evolutionary
    'EvolutionaryGame',
    'EvolutionaryStableStrategy',
    'ReplicatorDynamics',
    'HawkDoveGame',
    'FitnessLandscape',
    'PopulationDynamics',
    # Mechanism Design
    'MechanismDesign',
    'SocialChoiceFunction',
    'VickreyAuction',
    'IncentiveCompatibility',
    'RevelationPrinciple',
    'VCGMechanism',
]
