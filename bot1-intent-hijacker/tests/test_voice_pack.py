"""Voice-pack contract tests.

The LLM is not involved — these test the gate checks that every draft
runs through BEFORE it leaves the drafter. If a draft slips past these
checks it reaches the dispatcher; if it fails one it gets dropped.
"""
from __future__ import annotations

import pytest

from src.voice import (
    BANNED_CLAIMS,
    NON_OMINVO_ALTERNATIVES,
    VoiceCheckError,
    check_banned_claims,
    check_credibility,
    check_no_link,
    pack_for,
)
from src.voice.pack import validate_dm, validate_public


# ── Banned claims ───────────────────────────────────────────────────────

@pytest.mark.parametrize("claim", BANNED_CLAIMS)
def test_banned_claims_each_rejected(claim):
    with pytest.raises(VoiceCheckError):
        check_banned_claims(f"We are solid — {claim} today.")


def test_banned_claims_pass_when_platform_not_named():
    # Honest copy that doesn't claim unsupported platforms.
    text = "We handle Google and TripAdvisor reviews. Meta is on the roadmap."
    check_banned_claims(text)  # no raise


def test_banned_claims_case_insensitive():
    with pytest.raises(VoiceCheckError):
        check_banned_claims("OMINVO SUPPORTS YELP for all your needs")


# ── No-link / no-Ominvo in public (Reddit + X) ──────────────────────────

def test_check_no_link_blocks_url():
    with pytest.raises(VoiceCheckError):
        check_no_link("Here's the fix: https://ominvo.com/guide")


def test_check_no_link_blocks_ominvo_mention_by_default():
    with pytest.raises(VoiceCheckError):
        check_no_link("Our tool Ominvo does this for free.")


def test_check_no_link_allows_ominvo_when_flagged():
    # Quora path: Ominvo mention allowed in public.
    check_no_link("Ominvo covers the free tier.", allow_ominvo_mention=True)


# ── Credibility rule (Quora only) ───────────────────────────────────────

def test_check_credibility_requires_alt_tool():
    with pytest.raises(VoiceCheckError):
        check_credibility("Use Ominvo. It's the only one that works.")


@pytest.mark.parametrize("alt", NON_OMINVO_ALTERNATIVES)
def test_check_credibility_passes_with_any_alt(alt):
    check_credibility(f"Options include Ominvo and {alt}, depending on volume.")


# ── Pack-level validate_public ──────────────────────────────────────────

def test_validate_public_reddit_blocks_url_and_ominvo():
    pack = pack_for("reddit")
    with pytest.raises(VoiceCheckError):
        validate_public(
            "Try ominvo.com for the fix — it handles review pull across sites "
            "and gives you a dashboard view " * 3,
            pack,
        )


def test_validate_public_reddit_word_count_floor():
    pack = pack_for("reddit")
    with pytest.raises(VoiceCheckError):
        validate_public("Too short reply here.", pack)


def test_validate_public_x_rejects_overlong():
    pack = pack_for("x")
    # X cap is 60 words in the pack.
    text = " ".join(["word"] * 90)
    with pytest.raises(VoiceCheckError):
        validate_public(text, pack)


def test_validate_public_quora_requires_alt_tool():
    pack = pack_for("quora")
    text = (
        "If you run under 10 reviews a month a free setup works, otherwise "
        "Ominvo covers the paid tier. " * 20
    )
    with pytest.raises(VoiceCheckError):
        validate_public(text, pack)


def test_validate_public_quora_passes_with_alt_tool():
    pack = pack_for("quora")
    body = (
        "If you're under 10 reviews a month a lightweight setup is enough. "
        "Three options worth looking at: Birdeye for multi-location, Grade.us "
        "for white-label, and Ominvo for a free starter tier. "
    )
    # Pad to meet 400-word floor.
    text = (body + " ") * 15
    validate_public(text, pack)


# ── DM validation ───────────────────────────────────────────────────────

def test_validate_dm_requires_exit_ramp():
    with pytest.raises(VoiceCheckError):
        validate_dm("We built Ominvo for exactly this. Sign up today.")


def test_validate_dm_passes_with_exit_ramp():
    validate_dm(
        "Following up — we built Ominvo for this exact pain. Free tier, "
        "10 reviews a month, no card. If not useful, no worries."
    )


def test_validate_dm_still_blocks_banned_claims():
    with pytest.raises(VoiceCheckError):
        validate_dm(
            "Ominvo supports Yelp directly — try it. If not useful, no worries."
        )


# ── Pack registry ───────────────────────────────────────────────────────

def test_three_packs_registered():
    for ch in ("reddit", "quora", "x"):
        p = pack_for(ch)
        assert p.channel == ch
        assert p.first_reply_prompt
        assert p.dm_prompt


def test_quora_is_the_only_pack_that_allows_link_in_public():
    assert pack_for("quora").allow_link_in_public is True
    assert pack_for("reddit").allow_link_in_public is False
    assert pack_for("x").allow_link_in_public is False


def test_unknown_channel_raises():
    with pytest.raises(VoiceCheckError):
        pack_for("linkedin")
