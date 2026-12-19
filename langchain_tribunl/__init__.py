"""LangChain adapter for Tribunl.

Precedent check before submit, verdict before pay, inside LangChain.
Implements the Tribunl framework adapter shared spec v0.1.
"""

from ._core import SPEC_VERSION, BudgetExceededError, TribunlCore
from .toolkit import TribunlToolkit

__version__ = "0.1.0"

__all__ = ["TribunlToolkit", "TribunlGateMiddleware", "TribunlCore",
           "BudgetExceededError", "SPEC_VERSION", "__version__"]


def __getattr__(name: str):
    if name == "TribunlGateMiddleware":
        from .middleware import TribunlGateMiddleware
        return TribunlGateMiddleware
    raise AttributeError(f"module {__name__!r} has no attribute "
                         f"{name!r}")
