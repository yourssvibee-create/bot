"""Topic discovery + ranking per niche.

Pulls candidate topics from YouTube suggest, Reddit hot posts, and Google
Trends rising queries, then ranks them by a simple demand/competition
score. Writes new candidates into bot5_topics.
"""
from .ranker import rank_and_persist, DiscoveredTopic

__all__ = ["rank_and_persist", "DiscoveredTopic"]
