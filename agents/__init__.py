"""
AutoGen agents for molecular synthesis.

CriticAgent is imported lazily so that validation (agents.validators) works
without AutoGen installed.
"""

__all__ = [
    "CriticAgent",
]


def __getattr__(name):
    """Lazy import of CriticAgent to avoid requiring AutoGen at import time."""
    if name == "CriticAgent":
        from agents.critic_agent import CriticAgent
        return CriticAgent
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
