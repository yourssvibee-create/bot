"""Procedural race-map generator.

Pipeline: region pick → race type → checkpoint path → prop placement → metadata → export.
"""
from .pipeline import generate_batch, generate_one

__all__ = ["generate_batch", "generate_one"]
