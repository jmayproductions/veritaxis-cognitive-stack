"""
Information Theory Module
==========================

Provides comprehensive information theory and coding theory.

This module implements:
- Entropy and mutual information
- Source coding theorems
- Channel capacity
- Error-correcting codes
- Data compression
- Cryptographic information theory
"""

from .core import (
    InformationTheoryModule,
    Entropy,
    JointEntropy,
    ConditionalEntropy,
    MutualInformation,
    KullbackLeibler,
    RelativeEntropy,
)

from .source_coding import (
    SourceCoding,
    HuffmanCode,
    ArithmeticCoding,
    ShannonCode,
    KraftInequality,
    SourceCodingTheorem,
)

from .channel_theory import (
    Channel,
    BinarySymmetricChannel,
    ChannelCapacity,
    ShannonTheorem,
    NoisyChannel,
    ChannelCodingTheorem,
)

from .error_correction import (
    ErrorCorrectingCode,
    HammingCode,
    LinearCode,
    ParityCheck,
    SyndromeDecoding,
    HammingDistance,
)

from .compression import (
    DataCompression,
    LosslessCompression,
    LossyCompression,
    RateDistortion,
    UniversalCoding,
    LempelZiv,
)

from .cryptography import (
    PerfectSecrecy,
    OneTimePad,
    ShannonSecrecy,
    Equivocation,
    InformationTheoreticSecurity,
    SecrecyCapacity,
)

__all__ = [
    # Core
    'InformationTheoryModule',
    'Entropy',
    'JointEntropy',
    'ConditionalEntropy',
    'MutualInformation',
    'KullbackLeibler',
    'RelativeEntropy',
    
    # Source Coding
    'SourceCoding',
    'HuffmanCode',
    'ArithmeticCoding',
    'ShannonCode',
    'KraftInequality',
    'SourceCodingTheorem',
    
    # Channel Theory
    'Channel',
    'BinarySymmetricChannel',
    'ChannelCapacity',
    'ShannonTheorem',
    'NoisyChannel',
    'ChannelCodingTheorem',
    
    # Error Correction
    'ErrorCorrectingCode',
    'HammingCode',
    'LinearCode',
    'ParityCheck',
    'SyndromeDecoding',
    'HammingDistance',
    
    # Compression
    'DataCompression',
    'LosslessCompression',
    'LossyCompression',
    'RateDistortion',
    'UniversalCoding',
    'LempelZiv',
    
    # Cryptography
    'PerfectSecrecy',
    'OneTimePad',
    'ShannonSecrecy',
    'Equivocation',
    'InformationTheoreticSecurity',
    'SecrecyCapacity',
]
