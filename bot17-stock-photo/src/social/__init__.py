"""Social-discovery dispatcher — Pinterest + Behance + Instagram.

Reuses Bot 2's cookie-based distribution pattern (same accounts, no new
account aging). Pinterest is the #1 driver of stock-image discovery;
Behance surfaces to enterprise buyers; Instagram is a weekly curated recap.
"""
from .dispatcher import promote

__all__ = ["promote"]
