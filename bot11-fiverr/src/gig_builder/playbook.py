"""Fiverr gig architecture playbook — distilled from 2026 top-seller research.

Every field of a Bot 14 gig is built to this spec. Keep it here (data, not
prose) so the LLM prompt, the assurance gate, and the publisher share one
source of truth.

Sources:
  * Fiverr Help Center — Creating a Gig / Gig best practices / Packages
    (https://help.fiverr.com/hc/en-us/articles/360010451397-Creating-a-Gig)
  * RankMyGig — Titles, Tags & Thumbnails That Rank (2026)
  * UniLink — Best Fiverr Gigs 2026 (pricing + packaging formula)
  * EduEarnHub — Fiverr Gig Title Character Examples 2026 (5-part description formula)
  * Huntlancer / Alejandro Rioja — Best-selling gig galleries 2026
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

# ─── Hard platform constraints (2026) ────────────────────────────────────
TITLE_MAX = 80
TITLE_TARGET_SOFT = 65          # fully visible in search grid
DESCRIPTION_MAX = 1200          # chars, not words
TAG_COUNT = 5
TAG_MAX_LEN = 20                # chars per tag
FAQ_MAX = 10
PACKAGE_COUNT = 3
PACKAGE_MIN_PRICE = 5           # some categories enforce $15+ / $80+ / $100+

# ─── Title formula ───────────────────────────────────────────────────────
TITLE_FORMULA = (
    'I will {specific_deliverable_and_platform} for {niche_or_use_case} '
    '{outcome_qualifier}'
)
TITLE_BANNED_ADJECTIVES = [
    "expertly", "professionally", "amazingly", "beautifully", "stunning",
    "awesome", "perfect", "incredible", "outstanding", "quality",
]

# ─── Tag architecture (5 tags, 3 layers) ─────────────────────────────────
# Tags 1-2: core service noun (what buyers type)
# Tags 3-4: platform / technical context
# Tag  5  : problem / outcome intent (pain point)
TAG_LAYERS = {
    "core_service": {"count": 2, "description": "The main phrase buyers type"},
    "platform_tech": {"count": 2, "description": "Tools, standards, formats"},
    "outcome_pain": {"count": 1, "description": "The urgent pain / outcome"},
}

# ─── Description structure (5 parts, under 1200 chars total) ─────────────
DESCRIPTION_STRUCTURE = [
    {
        "name": "hook",
        "lines": 1,
        "guidance": "Restate the outcome and the niche. No flowery intro.",
    },
    {
        "name": "what_you_get",
        "lines": "3-5 bullets",
        "guidance": "Specific deliverables. Checkmarks or dashes. Front-load the concrete nouns.",
    },
    {
        "name": "why_me",
        "lines": "1-2",
        "guidance": "One line of believable proof — years of experience, niche, number of projects. Never overclaim certifications.",
    },
    {
        "name": "process",
        "lines": "3 numbered steps",
        "guidance": "Order → brief → deliver. Buyer wants to know exactly what will happen.",
    },
    {
        "name": "cta",
        "lines": 1,
        "guidance": "Soft close: 'Message me before ordering so I can confirm scope' OR 'Choose a package to get started'.",
    },
]

# ─── Package tier formula ────────────────────────────────────────────────
# Multipliers off the category's competitor-median price (from the assurance
# bundle). Basic undercuts the floor so the gig surfaces in price filters;
# Premium is where the margin lives.
TIER_FORMULA: dict[str, dict[str, Any]] = {
    "basic": {
        "name_options": ["Starter", "Basic", "Essential", "Starter Pack"],
        "price_multiplier": 0.85,         # 85% of competitor median
        "delivery_days": 3,
        "revisions": 1,
        "description_chars": 100,
        "scope": "The smallest meaningful deliverable the buyer can evaluate.",
    },
    "standard": {
        "name_options": ["Growth", "Standard", "Advanced", "Most Popular"],
        "price_multiplier": 1.75,
        "delivery_days": 5,
        "revisions": 2,
        "description_chars": 100,
        "scope": "The deliverable most buyers actually need. Mark as popular.",
    },
    "premium": {
        "name_options": ["Pro", "Premium", "Enterprise", "Complete"],
        "price_multiplier": 3.5,
        "delivery_days": 7,
        "revisions": 3,
        "description_chars": 100,
        "scope": "Everything in Standard + the add-ons buyers normally pay separately for. Where margin lives.",
    },
}

# ─── FAQ archetype (3–7 questions) ───────────────────────────────────────
# A good FAQ pre-emptively answers the questions that otherwise become
# pre-order messages. Each entry is {trigger, template_q, template_a_hint}.
FAQ_ARCHETYPE = [
    {"trigger": "any",            "q": "What do you need from me to start?",
     "a_hint": "List the requirement fields verbatim. 1-2 sentences."},
    {"trigger": "any",            "q": "How long will my order take?",
     "a_hint": "State delivery days per tier and whether rush is possible."},
    {"trigger": "any",            "q": "What is your revision policy?",
     "a_hint": "Revisions per tier, what counts as a revision, timeframe."},
    {"trigger": "creative",       "q": "Do you include source files?",
     "a_hint": "Yes/no, which tiers, which formats (PSD, AI, Figma, DOCX, etc.)."},
    {"trigger": "has_industry",   "q": "Do you work with my industry / niche?",
     "a_hint": "Name 3-5 niches you serve well; invite others to message first."},
    {"trigger": "high_price",     "q": "Can I see a sample first?",
     "a_hint": "Point to portfolio images or offer a small paid sample."},
    {"trigger": "any",            "q": "What if I need more than the Premium package?",
     "a_hint": "Invite custom offer / message before ordering."},
]

# ─── Requirements the buyer must provide ─────────────────────────────────
REQUIREMENT_ARCHETYPE = [
    {"name": "goal",       "text": "What is the outcome you want? (one paragraph)", "required": True},
    {"name": "audience",   "text": "Who is your target audience?",                  "required": True},
    {"name": "assets",     "text": "Share any assets (brand guidelines, prior work, references, logins if applicable).", "required": False},
    {"name": "deadline",   "text": "Is there a hard deadline we should know about?", "required": False},
    {"name": "voice_tone", "text": "Any voice / tone preferences? (examples welcome)", "required": False},
]

# ─── Gallery composition (3 images + optional video) ─────────────────────
GALLERY_PLAN = [
    {"slot": 1, "role": "headline",   "prompt_hint": "1200x800 PNG, big outcome text + niche badge, clean brand background."},
    {"slot": 2, "role": "portfolio",  "prompt_hint": "Portfolio sample screenshot or realistic mockup of the deliverable."},
    {"slot": 3, "role": "process",    "prompt_hint": "3-step process graphic (Order → Brief → Deliver) with icons."},
    {"slot": 4, "role": "video",      "prompt_hint": "30–60s pitch: outcome hook, 2 sample deliverables, sign-off with CTA."},
]


# ─── Helpers ─────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class CategoryPlaybook:
    """Per-category overrides. Falls back to the universal defaults above."""
    slug: str
    title_hint: str
    tier_price_floor: int
    required_portfolio_image: bool = True


CATEGORY_PLAYBOOKS: dict[str, CategoryPlaybook] = {
    "resume-writing":        CategoryPlaybook("resume-writing",        "ATS-ready + niche role in title",          25),
    "cold-email":            CategoryPlaybook("cold-email",            "mention industry + response rate",         40),
    "newsletter-writing":    CategoryPlaybook("newsletter-writing",    "mention frequency + audience size",        40),
    "product-descriptions":  CategoryPlaybook("product-descriptions",  "mention platform (Shopify/Etsy/Amazon)",   20),
    "social-media-content":  CategoryPlaybook("social-media-content",  "name platform + post count",               30),
    "logo-design":           CategoryPlaybook("logo-design",           "mention niche (restaurant / clinic / SaaS)",15),
    "proofreading-editing":  CategoryPlaybook("proofreading-editing",  "word count range in title",                15),
    "translation":           CategoryPlaybook("translation",           "language pair + specialty",                20),
    "seo":                   CategoryPlaybook("seo",                   "mention CMS + deliverable type",           35),
    "youtube-thumbnails":    CategoryPlaybook("youtube-thumbnails",    "niche + CTR angle",                        15),
    "linkedin-profile":      CategoryPlaybook("linkedin-profile",      "role seniority + industry",                35),
    "email-copywriting":     CategoryPlaybook("email-copywriting",     "specify sequence vs single + industry",    50),
}


def for_category(slug: str) -> CategoryPlaybook | None:
    return CATEGORY_PLAYBOOKS.get(slug)
