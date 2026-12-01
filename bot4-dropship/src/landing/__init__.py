"""Next.js landing page generator + Vercel deploy."""
from .vercel import deploy_landing, LandingResult

__all__ = ["deploy_landing", "LandingResult"]
