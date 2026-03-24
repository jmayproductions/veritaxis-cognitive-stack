"""
Category Theory
===============

Categories, functors, natural transformations, and categorical structures.
"""

from .core import (
    CategoryModule,
    Category,
    CategoryObject,
    Morphism,
    IdentityMorphism,
    ComposeMorphisms
)

from .functors import (
    Functor,
    FunctorType,
    Covariant,
    Contravariant,
    Bifunctor,
    FunctorComposition
)

from .natural_transformations import (
    NaturalTransformation,
    NaturalIsomorphism,
    ComponentMap,
    NaturalitySquare,
    VerticalComposition,
    HorizontalComposition
)

from .limits import (
    Limit,
    Colimit,
    Product,
    Coproduct,
    Equalizer,
    Coequalizer
)

from .adjunctions import (
    Adjunction,
    LeftAdjoint,
    RightAdjoint,
    Unit,
    Counit,
    AdjunctionTriangle
)

from .monads import (
    Monad,
    MonadStructure,
    Kleisli,
    EilenbergMoore,
    MonadLaws,
    MonadicComposition
)

__all__ = [
    # Core
    'CategoryModule', 'Category', 'CategoryObject',
    'Morphism', 'IdentityMorphism', 'ComposeMorphisms',
    # Functors
    'Functor', 'FunctorType', 'Covariant',
    'Contravariant', 'Bifunctor', 'FunctorComposition',
    # Natural Transformations
    'NaturalTransformation', 'NaturalIsomorphism', 'ComponentMap',
    'NaturalitySquare', 'VerticalComposition', 'HorizontalComposition',
    # Limits
    'Limit', 'Colimit', 'Product',
    'Coproduct', 'Equalizer', 'Coequalizer',
    # Adjunctions
    'Adjunction', 'LeftAdjoint', 'RightAdjoint',
    'Unit', 'Counit', 'AdjunctionTriangle',
    # Monads
    'Monad', 'MonadStructure', 'Kleisli',
    'EilenbergMoore', 'MonadLaws', 'MonadicComposition'
]
