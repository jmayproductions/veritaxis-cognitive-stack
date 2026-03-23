"""
Politigon Data Ingestion Adapters
===================================
Pull real-world signals from public data sources and convert to
Politigon signal dataclasses ready for CorruptionEngine.compute().

Adapters:
    OpenSecretsAdapter — FEC/PAC donor data → CCHISignals, GFSSignals
    GovTrackAdapter    — vote records, bill sponsorship → PLSISignals, PVISignals
    FECAdapter         — dark money, independent expenditures → CCHISignals, LPRSignals

All adapters support offline/mock mode for testing and local use.
Live API calls require keys set via environment variables.
"""

from .opensecrets import OpenSecretsAdapter
from .govtrack import GovTrackAdapter
from .fec import FECAdapter

__all__ = ["OpenSecretsAdapter", "GovTrackAdapter", "FECAdapter"]
