"""FTC disclosure gate — placement-aware, not just presence.

FTC's "clear and conspicuous" standard means the disclosure must be visible
BEFORE the reader has to expand, scroll, or tap "more". Bare-presence regex
passes if the hashtag is buried at position 500; that is not conspicuous.

Hard rules enforced:
  1. At least one of #ad / #affiliate / #sponsored appears in the caption.
  2. The FIRST occurrence lands inside the first N characters (platform-
     specific; TikTok/IG default 125, which matches the fold most mobile
     clients show before "more").
  3. The tag is not inside a wall of >HASHTAG_WALL hashtags (a wall is
     treated as decoration, not disclosure).

Raises FTCViolation on fail. Caller decides whether to reject the post or
rewrite the caption.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_DISCLOSURE_RE = re.compile(r"#(ad|affiliate|sponsored)\b", re.IGNORECASE)
_HASHTAG_RE = re.compile(r"#\w+")
HASHTAG_WALL = 6  # six or more consecutive hashtags = decoration block

_PLATFORM_FOLD = {
    "tiktok": 125,
    "ig_reels": 125,
    "yt_shorts": 150,
    "fb_reels": 180,
}


class FTCViolation(RuntimeError):
    pass


@dataclass
class FTCCheck:
    ok: bool
    reason: str | None
    position: int | None


def check(caption: str, platform: str) -> FTCCheck:
    if not caption:
        return FTCCheck(False, "empty_caption", None)

    m = _DISCLOSURE_RE.search(caption)
    if not m:
        return FTCCheck(False, "no_disclosure_tag", None)

    pos = m.start()
    fold = _PLATFORM_FOLD.get(platform, 125)
    if pos >= fold:
        return FTCCheck(False, f"disclosure_after_fold:{pos}>={fold}", pos)

    # Check that the disclosure isn't inside a hashtag wall. Find the longest
    # run of consecutive hashtags that contains this position.
    tags = list(_HASHTAG_RE.finditer(caption))
    run_len = 1
    for i, t in enumerate(tags):
        if t.start() <= pos <= t.end():
            # count adjacent hashtags (separated by whitespace only) before+after
            run_len = 1
            j = i - 1
            while j >= 0 and caption[tags[j].end():tags[j + 1].start()].strip() == "":
                run_len += 1
                j -= 1
            j = i + 1
            while j < len(tags) and caption[tags[j - 1].end():tags[j].start()].strip() == "":
                run_len += 1
                j += 1
            break
    if run_len >= HASHTAG_WALL:
        return FTCCheck(False, f"disclosure_inside_hashtag_wall:{run_len}", pos)

    return FTCCheck(True, None, pos)


def assert_ftc(caption: str, platform: str) -> None:
    r = check(caption, platform)
    if not r.ok:
        raise FTCViolation(f"FTC: {r.reason}")
