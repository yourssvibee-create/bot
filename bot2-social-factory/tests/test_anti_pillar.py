"""Anti-pillar gate contract tests.

These tests do not call the LLM — they only verify that `anti_pillar.check`
rejects the patterns the brief forbids and accepts the patterns it endorses.
"""
from __future__ import annotations

import pytest

from src import anti_pillar


def _rules(findings):
    return {f.rule for f in findings}


# ── "we" not "I" ────────────────────────────────────────────────────────

@pytest.mark.parametrize("bad", [
    "I built Ominvo because nobody else did.",
    "I made this tool for salon owners.",
    "My customers kept asking for a dashboard.",
    "I'm the founder of Ominvo.",
    "As a solo founder, I needed to ship fast.",
    "I launched Ominvo last fall.",
])
def test_we_not_i_catches_solo_founder(bad):
    assert "we_not_i" in _rules(anti_pillar.check(bad))


@pytest.mark.parametrize("ok", [
    "We built Ominvo because owners kept asking.",
    "One owner told us: 'I think the dashboard is clean.' — a direct quote.",
    "I think Google ranks response time higher than most people realize.",
    "Our owners reply inside the alert window.",
])
def test_we_not_i_allows_team_voice_and_quoted_I(ok):
    assert "we_not_i" not in _rules(anti_pillar.check(ok))


# ── US English ──────────────────────────────────────────────────────────

@pytest.mark.parametrize("bad", [
    "We apologise for the delay.",
    "Nice colour palette on that dashboard.",
    "We optimised the alert pipeline.",
    "The organisation of reviews matters.",
    "We realised the fix was simple.",
    "Behaviour patterns tell you who to reply to first.",
])
def test_us_english_catches_british(bad):
    assert "us_english" in _rules(anti_pillar.check(bad))


def test_us_english_allows_us_forms():
    ok = "We apologize for the delay. The color palette is clean. We optimized it."
    assert "us_english" not in _rules(anti_pillar.check(ok))


# ── Banned product claims ───────────────────────────────────────────────

@pytest.mark.parametrize("bad", [
    "Ominvo supports Yelp now.",
    "We integrate with Trustpilot directly.",
    "Works with Meta reviews out of the box.",
    "Facebook reviews are now live.",
    "Instagram reviews are supported.",
])
def test_banned_claims_catches_each(bad):
    assert "banned_claim" in _rules(anti_pillar.check(bad))


def test_banned_claims_allow_coming_soon_phrasing():
    ok = "Meta is on the roadmap. Trustpilot and Yelp are coming soon — not shipped."
    assert "banned_claim" not in _rules(anti_pillar.check(ok))


# ── Hype opening ────────────────────────────────────────────────────────

@pytest.mark.parametrize("bad", [
    "🚀 Just launched the Chad tier 🚀",
    "Big news: we hit 1000 users.",
    "Excited to announce our new dashboard.",
    "BREAKING: new feature live.",
])
def test_hype_opening_catches(bad):
    assert "hype_opening" in _rules(anti_pillar.check(bad))


def test_hype_opening_allows_sober_opener():
    ok = "A salon in Phoenix went 3.2 to 4.6 in 90 days."
    assert "hype_opening" not in _rules(anti_pillar.check(ok))


# ── Fake vulnerability ──────────────────────────────────────────────────

@pytest.mark.parametrize("bad", [
    "Nobody wanted to hire me so I built this.",
    "I almost gave up on the whole thing.",
    "I was broke and built Ominvo in my kitchen.",
    "Got fired, so I built this review tool.",
])
def test_fake_vulnerability_catches(bad):
    assert "fake_vulnerability" in _rules(anti_pillar.check(bad))


# ── AI listicle phrasing ────────────────────────────────────────────────

@pytest.mark.parametrize("bad", [
    "10 ways to automate review management.",
    "Top 7 tips for responding to bad reviews.",
    "Here are 5 reasons your rating is dropping.",
    "3 tricks every salon owner should know.",
])
def test_listicle_catches(bad):
    assert "ai_listicle" in _rules(anti_pillar.check(bad))


def test_listicle_allows_numbered_rules_inside_body():
    # The advice-post template numbers rules 1..3. That is structure, not a
    # listicle opener.
    ok = (
        "Every review answered. Every reply drafted.\n"
        "Here's what worked.\n"
        "1. Reply inside 48 hours.\n"
        "2. Acknowledge before you defend.\n"
        "3. Three sentences max.\n"
    )
    assert "ai_listicle" not in _rules(anti_pillar.check(ok))


# ── Emoji stuffing ──────────────────────────────────────────────────────

def test_emoji_stuff_catches_three_plus():
    bad = "Fast. Accurate. Loved by owners. 🚀🚀🚀"
    assert "emoji_stuff" in _rules(anti_pillar.check(bad))


def test_emoji_stuff_allows_up_to_two():
    ok = "Fast. Accurate. Loved by owners. 🚀✨"
    assert "emoji_stuff" not in _rules(anti_pillar.check(ok))


# ── X / Bluesky / Threads — no "what do you think?" ─────────────────────

@pytest.mark.parametrize("platform", ["x", "bluesky", "threads"])
def test_no_wdyt_on_short_platforms(platform):
    bad = "Three signals move Google local ranking. What do you think?"
    assert "no_wdyt" in _rules(anti_pillar.check(bad, platform=platform))


def test_wdyt_allowed_on_long_platforms():
    # LinkedIn / Medium are fine — the rule is X / Bluesky / Threads only.
    ok = "Three signals move Google local ranking. What do you think?"
    assert "no_wdyt" not in _rules(anti_pillar.check(ok, platform="linkedin"))


# ── Quora credibility rule ──────────────────────────────────────────────

def test_quora_credibility_requires_non_ominvo_tool():
    bad = "Use Ominvo. It handles everything you need."
    assert "quora_credibility" in _rules(anti_pillar.check(bad, platform="quora"))


@pytest.mark.parametrize("tool", anti_pillar.NON_OMINVO_ALTERNATIVES)
def test_quora_credibility_passes_with_any_alt(tool):
    body = f"Options include Ominvo and {tool}, depending on volume."
    assert "quora_credibility" not in _rules(anti_pillar.check(body, platform="quora"))


def test_credibility_not_enforced_outside_quora():
    body = "Use Ominvo. It handles everything you need."
    assert "quora_credibility" not in _rules(anti_pillar.check(body, platform="linkedin"))


# ── Integration: a clean we-voice sample passes everything ──────────────

def test_clean_sample_passes():
    sample = (
        "Every review answered. Every reply drafted. Every owner alerted.\n\n"
        "A salon in Phoenix went from 3.2 to 4.6 in 90 days. Here's what "
        "actually worked.\n\n"
        "1. Reply inside 48 hours or don't bother. Google reads response "
        "time as 'owner is active' and ranks accordingly.\n"
        "2. Acknowledge before you defend. Future readers care how it was "
        "handled, not who was right.\n"
        "3. Keep public replies to three sentences. Move disputes to email.\n\n"
        "Most tools for this are built for enterprise chains with 500 "
        "locations. Ominvo is built for one shop. Free tier is live at "
        "ominvo.com."
    )
    findings = anti_pillar.check(sample, platform="linkedin")
    assert findings == [], anti_pillar.summarize(findings)


def test_passes_shortcut():
    assert anti_pillar.passes("A dentist in Phoenix went 3.2 to 4.6 in 90 days.")
    assert not anti_pillar.passes("I built Ominvo because nobody wanted to hire me.")


# ─── shop_mode (Bot 4 dropship) ─────────────────────────────────────────

class TestShopMode:
    """shop_mode uses a different rule set — I-voice is allowed, Ominvo
    brand references are banned, fake urgency / counts / medical claims
    are banned, copyright characters flagged."""

    def test_i_voice_allowed_in_shop_mode(self):
        # Review-style first person is the whole point of shop_mode.
        body = "I bought this cleaner last month for my grout. Works."
        assert "we_not_i" not in _rules(anti_pillar.check(body, mode="shop"))

    @pytest.mark.parametrize("bad", [
        "Ominvo's dashboard makes this easy.",
        "If you need review management, start here.",
        "The Chad tier covers unlimited locations.",
        "Follow @omin_vo for more tips.",
        "This is from the Ominvo team.",
    ])
    def test_ominvo_brand_leak_banned(self, bad):
        assert "ominvo_brand_leak" in _rules(anti_pillar.check(bad, mode="shop"))

    def test_ominvo_brand_leak_not_flagged_in_omin_vo_mode(self):
        # The Ominvo-brand voice is SUPPOSED to say "review management" —
        # that would be a bug in omin_vo_mode. Confirm the rule is scoped.
        body = "Ominvo's dashboard makes review management easy."
        assert "ominvo_brand_leak" not in _rules(anti_pillar.check(body, mode="omin_vo"))

    @pytest.mark.parametrize("bad", [
        "Only 2 left in stock!",
        "Hurry, only 5 left before it sells out.",
        "Last chance before price doubles.",
        "Selling out fast — grab yours.",
        "Expires in 60 minutes.",
        "Flash time offer — today only.",
    ])
    def test_fake_urgency_catches(self, bad):
        assert "fake_urgency" in _rules(anti_pillar.check(bad, mode="shop"))

    @pytest.mark.parametrize("bad", [
        "Over 10,000 sold this year.",
        "15,000+ happy customers.",
        "50000 users and counting.",
        "Over 10k sold worldwide.",
    ])
    def test_fake_count_catches(self, bad):
        assert "fake_count" in _rules(anti_pillar.check(bad, mode="shop"))

    def test_fake_count_allows_small_unexaggerated_numbers(self):
        ok = "Tried it on 3 surfaces and it worked each time."
        assert "fake_count" not in _rules(anti_pillar.check(ok, mode="shop"))

    @pytest.mark.parametrize("bad", [
        "Cures your anxiety in 10 minutes.",
        "Treats chronic pain overnight.",
        "FDA-approved for daily use.",
        "Clinically proven to cure insomnia.",
    ])
    def test_medical_claims_catch(self, bad):
        assert "medical_claim" in _rules(anti_pillar.check(bad, mode="shop"))

    @pytest.mark.parametrize("bad", [
        "Pikachu enamel pin, limited run.",
        "Mickey Mouse-style sticker sheet.",
        "Harry Potter inspired wand holder.",
        "Baby Yoda plush replica.",
    ])
    def test_copyright_character_catches(self, bad):
        assert "copyright_character" in _rules(anti_pillar.check(bad, mode="shop"))

    def test_shared_rules_still_apply_in_shop_mode(self):
        # Hype openings, emoji stuffing, British spellings carry across.
        assert "hype_opening" in _rules(anti_pillar.check("🚀 Just launched 🚀", mode="shop"))
        assert "us_english" in _rules(anti_pillar.check("Nice colour.", mode="shop"))
        assert "emoji_stuff" in _rules(anti_pillar.check("Fast. Cheap. Good. 🚀🚀🚀", mode="shop"))

    def test_clean_shop_caption_passes(self):
        caption = (
            "Bought this grout cleaner last month for my bathroom. "
            "Actually worked. Yes it's this good — link in bio."
        )
        findings = anti_pillar.check(caption, platform="tiktok", mode="shop")
        assert findings == [], anti_pillar.summarize(findings)
