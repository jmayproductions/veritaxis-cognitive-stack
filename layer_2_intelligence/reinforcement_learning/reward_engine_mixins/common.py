"""Common utilities for Reward Engine mixins."""

try:
    import numpy as np
except ImportError:  # pragma: no cover - numpy optional
    np = None

try:
    import random
except ImportError:  # pragma: no cover - random always available but keep safe
    random = None

try:
    from collections import deque, defaultdict
except ImportError:  # pragma: no cover
    deque = None
    defaultdict = None

import copy
import math

__all__ = [
    "np",
    "random",
    "deque",
    "defaultdict",
    "copy",
    "math",
]
