"""Groq JSON score — demand × saturation × marketability → total_score."""
from .scorer import score_concepts

__all__ = ["score_concepts"]
