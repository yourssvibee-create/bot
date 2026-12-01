"""Script generator with hard virality-beat structure.

Every short follows 4 beats (hook, promise, payoff, cta); every long-form
follows 6 (hook, context, stakes, revelation, deepening, cta). The
generator refuses to emit a script that doesn't cover all beats.
"""
from .generator import generate_script, Beat, Script

__all__ = ["generate_script", "Beat", "Script"]
