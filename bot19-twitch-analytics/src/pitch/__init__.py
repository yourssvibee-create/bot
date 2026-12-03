"""Pitch dispatch — Resend email (primary) + nodriver Twitch DM (secondary)."""
from .email_sender import send_email_pitch
from .dm_fallback import send_dm_pitch

__all__ = ["send_email_pitch", "send_dm_pitch"]
