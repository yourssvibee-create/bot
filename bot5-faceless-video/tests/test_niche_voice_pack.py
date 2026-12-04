"""Bot 5 per-niche voice-pack tests.

Covers:
  * src/niches/*                — prompt registration + format
  * src/captions/niche_styler   — per-niche style table
  * src/music/library_router    — source rules (trending banned on long-form)
  * src/validators/niche_anti_pillar — shared + per-niche forbidden topics
  * src/gate/virality           — new hard-fail rules (shock-in-3s,
                                  pattern-interrupt, unanswered-question,
                                  comment-bait)
  * src/config.upload_live      — alias to posting_live_enabled
"""
from __future__ import annotations

import pytest

from src.niches import NICHES, is_valid
from src.captions import CAPTION_STYLES, CaptionStyle, style_for
from src.music import pick_music
from src.music.library_router import MusicRuleError
from src.validators import niche_anti_pillar_check, niche_anti_pillar_passes
from src.gate.virality import evaluate
from src import config as _cfg


# ─── Registry ───────────────────────────────────────────────────────────

def test_three_niches_registered():
    assert NICHES == ("mysteries", "stoicism", "wealth")
    for n in NICHES:
        assert is_valid(n)
    assert not is_valid("politics")


def test_each_niche_has_longform_and_short_prompt():
    import importlib
    for n in NICHES:
        mod = importlib.import_module(f"src.niches.{n}")
        assert hasattr(mod, "LONGFORM_PROMPT")
        assert hasattr(mod, "SHORT_PROMPT")
        assert "{topic}" in mod.LONGFORM_PROMPT
        assert "{topic}" in mod.SHORT_PROMPT


def test_stoicism_prompt_forbids_philosopher_first():
    from src.niches.stoicism import LONGFORM_PROMPT
    assert "feeling-first" in LONGFORM_PROMPT.lower()
    assert "philosopher-first" in LONGFORM_PROMPT.lower()


def test_wealth_prompt_requires_shock_stat():
    from src.niches.wealth import LONGFORM_PROMPT
    assert "shock stat" in LONGFORM_PROMPT.lower() or "shock-stat" in LONGFORM_PROMPT.lower()


def test_mysteries_prompt_rejects_conspiracy():
    from src.niches.mysteries import LONGFORM_PROMPT
    assert "conspiracy" in LONGFORM_PROMPT.lower()


# ─── Caption styler ─────────────────────────────────────────────────────

def test_each_niche_has_a_caption_style():
    for n in NICHES:
        s = style_for(n)
        assert isinstance(s, CaptionStyle)
        assert s.niche == n


def test_caption_styles_are_distinct():
    styles = [CAPTION_STYLES[n] for n in NICHES]
    primaries = {s.primary_color for s in styles}
    fonts = {s.font_family for s in styles}
    assert len(primaries) == 3, "each niche must have a distinct primary color"
    assert len(fonts) == 3, "each niche must have a distinct font family"


def test_wealth_uses_green_and_allows_emoji():
    s = style_for("wealth")
    assert s.primary_color.upper().startswith("#00FF")
    assert s.emoji_accents  # at least one allowed


def test_stoicism_uppercase_and_wider_tracking():
    s = style_for("stoicism")
    assert s.uppercase is True
    assert s.letter_spacing_em > 0


def test_mysteries_no_emoji():
    assert style_for("mysteries").emoji_accents == ()


def test_unknown_niche_raises():
    with pytest.raises(ValueError):
        style_for("politics")  # type: ignore[arg-type]


# ─── Music router ───────────────────────────────────────────────────────

def test_trending_banned_for_mysteries_longform():
    with pytest.raises(MusicRuleError):
        pick_music("mysteries", "longform", "trending_commercial_safe")


def test_trending_banned_for_stoicism_any_format():
    with pytest.raises(MusicRuleError):
        pick_music("stoicism", "longform", "trending_commercial_safe")
    with pytest.raises(MusicRuleError):
        pick_music("stoicism", "short", "trending_commercial_safe")


def test_trending_allowed_for_wealth_shorts_only():
    ok = pick_music("wealth", "short", "trending_commercial_safe")
    assert ok.source == "trending_commercial_safe"
    with pytest.raises(MusicRuleError):
        pick_music("wealth", "longform", "trending_commercial_safe")


def test_mix_db_is_negative_18():
    pick = pick_music("mysteries", "longform", "self_licensed")
    assert pick.mix_db == -18.0


def test_wealth_longform_allows_silence_cut():
    pick = pick_music("wealth", "longform", "self_licensed")
    assert pick.silence_cut_on_stat_lands is True
    pick = pick_music("wealth", "short", "self_licensed")
    assert pick.silence_cut_on_stat_lands is False


# ─── Niche anti-pillar ──────────────────────────────────────────────────

@pytest.mark.parametrize("niche", NICHES)
def test_shared_bans_hit_every_niche(niche):
    assert "politics" in {f.rule for f in niche_anti_pillar_check(
        "Vote for Democrat candidate", niche)}
    assert "religion" in {f.rule for f in niche_anti_pillar_check(
        "Jesus Christ saves you", niche)}
    assert "ominvo_leak" in {f.rule for f in niche_anti_pillar_check(
        "Check out ominvo.com for more", niche)}
    assert "copyright_character" in {f.rule for f in niche_anti_pillar_check(
        "The Pikachu that vanished.", niche)}


def test_mysteries_conspiracy_banned():
    assert "conspiracy" in {f.rule for f in niche_anti_pillar_check(
        "The government covered it up.", "mysteries")}


def test_stoicism_afterlife_and_guru_banned():
    assert "afterlife" in {f.rule for f in niche_anti_pillar_check(
        "The soul survives death.", "stoicism")}
    assert "guru_cliche" in {f.rule for f in niche_anti_pillar_check(
        "Crush your goals today.", "stoicism")}


def test_wealth_manifestation_and_grq_banned():
    assert "manifestation" in {f.rule for f in niche_anti_pillar_check(
        "The universe will provide abundance.", "wealth")}
    assert "get_rich_quick" in {f.rule for f in niche_anti_pillar_check(
        "Get rich quick with this trick.", "wealth")}
    assert "health_claim" in {f.rule for f in niche_anti_pillar_check(
        "This cures your anxiety.", "wealth")}


def test_clean_niche_script_passes():
    mysteries = "An entire colony vanished leaving one word carved on a post."
    stoicism = "You are angry at something you cannot control."
    wealth = "If you save five dollars a day starting at 25, you retire with 1.2 million."
    assert niche_anti_pillar_passes(mysteries, "mysteries")
    assert niche_anti_pillar_passes(stoicism, "stoicism")
    assert niche_anti_pillar_passes(wealth, "wealth")


def test_unknown_niche_rejects():
    with pytest.raises(ValueError):
        niche_anti_pillar_check("any text", "politics")  # type: ignore[arg-type]


# ─── Virality gate — new hard-fail rules ────────────────────────────────

def _beats_clean_short():
    return [
        {"beat": "hook", "seconds": 3,
         "text": "Why did an entire colony vanish without a trace?"},
        {"beat": "promise", "seconds": 5,
         "text": "The one word carved on a post is the only clue we have."},
        {"beat": "payoff", "seconds": 30,
         "text": "In 1587 the Roanoke settlers disappeared. The word 'Croatoan'."},
        {"beat": "cta", "seconds": 5,
         "text": "Comment your theory on what happened to them."},
    ]


def test_clean_short_passes_gate():
    r = evaluate(_beats_clean_short(), total_duration=43.0, fmt="short")
    assert r.passed, r.reasons


def test_gate_fails_when_hook_slow_to_shock():
    beats = _beats_clean_short()
    beats[0]["seconds"] = 7  # slow hook
    r = evaluate(beats, total_duration=47.0, fmt="short")
    assert not r.passed
    assert any(c["name"] == "shock_in_3s" and not c["ok"] for c in r.reasons)


def test_gate_fails_without_question_hook():
    beats = _beats_clean_short()
    beats[0]["text"] = "A colony vanished without trace."  # no question, no stem
    r = evaluate(beats, total_duration=43.0, fmt="short")
    assert not r.passed
    assert any(c["name"] == "unanswered_question" and not c["ok"] for c in r.reasons)


def test_gate_fails_without_comment_bait():
    beats = _beats_clean_short()
    beats[-1]["text"] = "Subscribe for more content."  # no question or 'comment'
    r = evaluate(beats, total_duration=43.0, fmt="short")
    assert not r.passed
    assert any(c["name"] == "comment_bait" and not c["ok"] for c in r.reasons)


def test_longform_pattern_interrupt_fails_on_long_beat():
    beats = [
        {"beat": "hook", "seconds": 3, "text": "Why did Roanoke vanish?"},
        {"beat": "context", "seconds": 45, "text": "1587 colony founded."},
        {"beat": "stakes", "seconds": 60, "text": "Nothing like it in US history."},
        # Deliberate: one beat > 180s to trip pattern_interrupt.
        {"beat": "revelation", "seconds": 200, "text": "The full story beat by beat."},
        {"beat": "deepening", "seconds": 120, "text": "A lesser-known angle."},
        {"beat": "cta", "seconds": 20, "text": "Comment your theory below."},
    ]
    r = evaluate(beats, total_duration=448.0, fmt="longform")
    assert not r.passed
    assert any(c["name"] == "pattern_interrupt" and not c["ok"] for c in r.reasons)


# ─── config.upload_live alias ──────────────────────────────────────────

def test_upload_live_mirrors_posting_live(monkeypatch):
    monkeypatch.delenv("BOT5_POSTING_LIVE", raising=False)
    assert _cfg.upload_live() is False
    monkeypatch.setenv("BOT5_POSTING_LIVE", "true")
    assert _cfg.upload_live() is True
    assert _cfg.posting_live_enabled() is True
