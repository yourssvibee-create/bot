"""Monthly engagement email — sent 1st of each month after payouts
process. Payout confirmation + personal stats + leaderboard + two new
assets. Exact copy from the Bot 8 voice pack.

Separation of concerns (same as welcome_kit_generator):
  - This module renders text only.
  - A caller (engagement/dispatcher or a cron job) pulls the numbers
    from bot8_payouts / bot8_conversions / bot8_affiliates and passes
    them in.

Leaderboard anonymizes nothing — the voice pack uses @handles directly,
which affiliates expect to see.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Sequence


@dataclass(frozen=True)
class LeaderboardRow:
    handle: str            # with leading @
    amount_usd: Decimal


@dataclass(frozen=True)
class NewAsset:
    label: str             # e.g. "new tweet thread template"
    url: str


@dataclass(frozen=True)
class MonthlyEmail:
    subject: str
    body: str


def _money(v: Decimal) -> str:
    """$1,234.56 — never a trailing zero mismatch between affiliates."""
    q = v.quantize(Decimal("0.01"))
    s = f"{q:,.2f}"
    return f"${s}"


def _format_leaderboard(rows: Sequence[LeaderboardRow]) -> str:
    out: list[str] = []
    for i, r in enumerate(rows[:5], start=1):
        out.append(f"{i}. {r.handle} — {_money(r.amount_usd)}")
    return "\n".join(out) if out else "(no qualifying affiliates yet)"


def _format_assets(assets: Sequence[NewAsset]) -> str:
    return "\n".join(f"- {a.label}" for a in assets) or "- (no new assets this month)"


def render(
    *,
    name: str,
    month_label: str,                    # e.g. "November"
    earnings_usd: Decimal,
    signups_attributed: int,
    active_subscribers: int,
    leaderboard: Sequence[LeaderboardRow],
    new_assets: Sequence[NewAsset],
    dashboard_url: str,
) -> MonthlyEmail:
    safe_name = (name or "there").strip()
    subject = f"Your {month_label} earnings: {_money(earnings_usd)}"
    body = f"""\
Hey {safe_name} —

Your {month_label} earnings: {_money(earnings_usd)} — paid out today.
Signups attributed: {signups_attributed}
Active subscribers: {active_subscribers}

Top 5 affiliates this month:
{_format_leaderboard(leaderboard)}

Two new assets dropped this week:
{_format_assets(new_assets)}

Both linked here: {dashboard_url}

Keep shipping.
— Ominvo team
"""
    return MonthlyEmail(subject=subject, body=body)
