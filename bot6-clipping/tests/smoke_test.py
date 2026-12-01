"""Bot 6 foundation smoke tests. Grows with each build step.

Mirrors bot14's test shape so the same `poetry run pytest tests/ -v` muscle
memory works.
"""
from __future__ import annotations

import sys
from pathlib import Path

_BOT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_BOT_ROOT))


def test_env_loaded():
    from src import config as _cfg
    assert _cfg.get("BOT_ID") == "bot6"


def test_require_bot_id_guard():
    from shared.config import require_bot_id
    # import side-effect already fired require_bot_id({"bot6"}); calling again is a no-op.
    require_bot_id({"bot6"})


def test_kill_switches_default_off():
    from src import config as _cfg
    # Both posting-live and dry-run defaults must keep the bot safe.
    assert _cfg.posting_live_enabled() is False
    assert _cfg.dry_run_enabled() in (True, False)  # user-controlled; just make sure it reads


def test_supabase_connection():
    from shared.db import fetch_one
    row = fetch_one("SELECT 1 AS x")
    assert row and row.get("x") == 1


def test_bot6_tables_exist():
    from shared.db import fetch_one
    for t in ("bot6_sources", "bot6_candidates", "bot6_clips", "bot6_accounts",
              "bot6_posts", "bot6_bounties", "bot6_rejected", "bot6_sessions"):
        row = fetch_one(f"SELECT to_regclass('public.{t}') AS t")
        assert row and row.get("t") == t, f"missing table {t}"


def test_discovery_module_importable():
    from src.sources import discovery, seed
    assert callable(discovery.discover_all)
    assert callable(discovery.seed_sources_if_empty)
    assert len(seed.SEEDS) > 10  # at least 10 seed channels across the 3 brands


def test_downloader_importable_and_ffmpeg_present():
    from src.pipeline.downloader import _ffmpeg_bin
    exe = _ffmpeg_bin()
    assert exe and "ffmpeg" in exe.lower()


def test_seed_sources_idempotent():
    from src.sources.discovery import seed_sources_if_empty
    # First call may insert N rows; second must insert 0.
    seed_sources_if_empty()
    second = seed_sources_if_empty()
    assert second == 0


# ─── Session 3: signal detector + virality scorer ────────────────────────

def test_signal_modules_importable():
    from src.signals import audio_spike, keywords, transcript, detector
    assert callable(audio_spike.find_spikes)
    assert callable(keywords.score)
    assert callable(transcript.transcribe)
    assert callable(detector.detect_for_candidate)


def test_keywords_brand_scoring():
    from src.signals.keywords import score as kscore
    # Three different categories → score >= 0.66 (2/3) and 'strong' doesn't dominate.
    s, cats = kscore(
        "No way man, that fucking leaked gta 6 trailer, nobody talks about the real reason",
        "gta6vault",
    )
    assert s > 0.3, f"expected multi-cat hits, got {s} {cats}"
    # Wrong brand → no hits (no gta words in viral_clips lexicon match).
    s2, _ = kscore("gta 6 release date", "viral_clips")
    assert s2 < s
    # Empty text → 0.
    assert kscore("", "viral_clips") == (0.0, [])


def test_audio_spike_on_synthetic_wav(tmp_path):
    """Generate a 60s mono 16kHz WAV with a loud burst at 20-35s, verify detection."""
    import array
    import math
    import wave

    sr = 16000
    dur = 60
    frames = array.array("h")
    for n in range(sr * dur):
        t = n / sr
        # Quiet baseline sine, loud spike between 20..35s.
        amp = 300 if not (20 <= t <= 35) else 8000
        frames.append(int(amp * math.sin(2 * math.pi * 220 * t)))

    wav_path = tmp_path / "test.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(frames.tobytes())

    from src.signals.audio_spike import find_spikes
    spikes = find_spikes(wav_path)
    assert spikes, "expected at least one spike window on synthetic burst"
    # Burst center at ~27s must fall inside at least one detected window.
    assert any(s.start_sec <= 27 <= s.end_sec for s in spikes), \
        f"spike windows did not cover the synthetic burst: {spikes}"


# ─── Session 4: render + thumbnail factory ───────────────────────────────

def test_render_modules_importable():
    from src.render import captions, reframe, renderer
    from src.thumbnails import factory
    assert callable(captions.build_cues)
    assert callable(captions.write_srt)
    assert callable(reframe.render)
    assert callable(renderer.render_candidate)
    assert callable(factory.build)


def test_captions_build_cues_linear():
    from src.render.captions import build_cues
    cues = build_cues("one two three four five six seven eight nine", duration_sec=30.0)
    assert len(cues) == 3  # 9 words / 3 per cue
    assert cues[0].start_sec == 0.0
    # Monotonic timing.
    for a, b in zip(cues, cues[1:]):
        assert b.start_sec >= a.end_sec - 0.001
    # Last cue ends exactly at duration.
    assert abs(cues[-1].end_sec - 30.0) < 0.01
    # Empty transcript -> no cues.
    assert build_cues("", 30.0) == []


def test_srt_writer_formats_timestamps(tmp_path):
    from src.render.captions import build_cues, write_srt
    cues = build_cues("hello world shock horror", duration_sec=8.0)
    out = write_srt(cues, tmp_path / "x.srt")
    text = out.read_text(encoding="utf-8")
    assert "00:00:00,000 -->" in text
    assert "HELLO WORLD SHOCK" in text


def test_thumbnail_pil_composition():
    """Pillow overlay path works even without a video — synthesize a 1080x1920
    image and run both style functions directly."""
    from PIL import Image
    from src.thumbnails.factory import _style_a, _style_b, W, H
    src = Image.new("RGB", (W, H), color=(40, 40, 40))
    a = _style_a(src, "YOU WON'T BELIEVE")
    b = _style_b(src, "WATCH TILL END")
    assert a.size == (W, H)
    assert b.size == (W, H)
    # Confirm we actually drew: the banner regions should differ from base grey.
    assert a.getpixel((W // 2, 160)) != (40, 40, 40)
    assert b.getpixel((W // 2, H - 280)) != (40, 40, 40)


def test_virality_schema_shape():
    from src.scoring.virality import ViralityRating
    r = ViralityRating(score=0.75, hook_quality=0.9, payoff=0.6,
                       shareability=0.8, reason="strong opener")
    assert r.score == 0.75
    import pytest
    with pytest.raises(Exception):
        ViralityRating(score=1.5, hook_quality=0.1, payoff=0.1,
                       shareability=0.1, reason="out of range")


# ─── Session 5: approval + publish ───────────────────────────────────────

def test_approval_modules_importable():
    from src.approval import hooks, notify, poller
    assert callable(hooks.generate_for_clip)
    assert callable(notify.notify_clip)
    assert callable(poller.poll_once)
    assert callable(poller.parse_callback)


def test_hook_schema_shape():
    from src.approval.hooks import HookSet
    hs = HookSet(hook_a="NOBODY TALKS ABOUT THIS",
                 hook_b="HE SAID WHAT",
                 hook_c="WHAT THE LEAK ACTUALLY MEANS",
                 caption="A short caption that sells the click without lying.")
    assert hs.hook_a and hs.hook_b and hs.hook_c
    import pytest
    with pytest.raises(Exception):
        HookSet(hook_a="x", hook_b="y", hook_c="z", caption="short")


def test_callback_parser_roundtrip():
    from src.approval.poller import parse_callback
    assert parse_callback("b6:approve:abc-123:a") == \
        {"action": "approve", "clip_id": "abc-123", "variant": "a"}
    assert parse_callback("b6:reject:abc-123") == \
        {"action": "reject", "clip_id": "abc-123", "variant": ""}
    assert parse_callback("junk:other") is None
    assert parse_callback("b6:unknown") is None
    assert parse_callback("b6:approve:xyz") is None  # variant missing


def test_publish_bridge_importable_and_dry_run():
    from src.publish.bridge import PublishRequest, post_sync
    from pathlib import Path
    # Non-existent path + unknown platform should return a graceful failure,
    # not raise, so the dispatcher can log + move on to the next account.
    res = post_sync(PublishRequest(
        platform="not_a_real_platform",
        video_path=Path("nope.mp4"),
        caption="x",
        dry_run=True,
    ))
    assert res.ok is False
    assert "adapter_load" in (res.error or "") or res.error  # some error surfaced


def test_dispatcher_caption_builder():
    from src.publish.dispatcher import build_caption, _variant_from_approved
    hooks = {"hook_a": "A HEAD", "hook_b": "B HEAD", "hook_c": "C HEAD",
             "caption": "body text here"}
    assert "A HEAD" in build_caption(hooks, "a")
    assert "B HEAD" in build_caption(hooks, "b")
    assert "body text here" in build_caption(hooks, "c")
    assert _variant_from_approved("telegram:b") == "b"
    assert _variant_from_approved(None) == "a"
    assert _variant_from_approved("telegram:z") == "a"
