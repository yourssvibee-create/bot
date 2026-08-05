import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import Link from 'next/link'
import SiteHeader from '@/components/home/SiteHeader'
import SiteFooter from '@/components/home/SiteFooter'

export const metadata: Metadata = {
  title: 'FAQ — Ominvo',
  description:
    'Answers to the most common questions about Ominvo — pricing, Google Business Profile connection, AI replies, tiers, beta launch, data security, and support.',
}

const GRADIENT_HEADING = {
  background: 'linear-gradient(90deg, #ffffff 0%, #ffffff 38%, #d4a44a 68%, #F5B84B 100%)',
  WebkitBackgroundClip: 'text' as const,
  backgroundClip: 'text' as const,
  color: 'transparent' as const,
}

const GOLD_DIVIDER = (
  <div className="max-w-5xl mx-auto px-4 sm:px-6 md:px-12">
    <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
  </div>
)

interface FaqItem {
  q: string
  a: ReactNode
  aPlain: string
}

interface FaqSection {
  id: string
  label: string
  items: FaqItem[]
}

const SECTIONS: FaqSection[] = [
  {
    id: 'pricing',
    label: 'Pricing & billing',
    items: [
      {
        q: 'How much does Ominvo cost?',
        a: (
          <>
            Three tiers. Noob is free forever — 5 AI replies per month and basic review alerts. Chad
            is $30/month, or $24/month when billed annually (saves $72/year) — unlimited AI replies,
            instant alerts, full analytics dashboard. GigaChad is $99/month, or $79/month annually
            (saves $240/year) — adds smart filters, competitor tracking, review generation, and team
            invites. Full breakdown on the{' '}
            <Link href="/pricing" className="text-[#F5B84B] hover:underline">
              pricing page
            </Link>
            .
          </>
        ),
        aPlain:
          'Three tiers. Noob is free forever — 5 AI replies per month and basic review alerts. Chad is $30/month, or $24/month when billed annually (saves $72/year) — unlimited AI replies, instant alerts, full analytics dashboard. GigaChad is $99/month, or $79/month annually (saves $240/year) — adds smart filters, competitor tracking, review generation, and team invites. Full breakdown on the pricing page at ominvo.com/pricing.',
      },
      {
        q: 'Is there a free plan?',
        a: 'Yes. Noob is free forever, no credit card required. You get 5 AI-drafted replies per month, instant alerts when new reviews come in, and the analytics dashboard. Enough to manage a low-volume listing and see how Ominvo fits your workflow before upgrading.',
        aPlain:
          'Yes. Noob is free forever, no credit card required. You get 5 AI-drafted replies per month, instant alerts when new reviews come in, and the analytics dashboard. Enough to manage a low-volume listing and see how Ominvo fits your workflow before upgrading.',
      },
      {
        q: 'Can I cancel anytime?',
        a: 'Yes. Cancel any time from your Settings page — no phone calls, no retention friction. You keep access until the end of your billing period, then drop to the free Noob tier. Monthly plans cancel at month-end. Annual plans cancel at the end of the paid year (no partial-year refunds, but you keep what you paid for).',
        aPlain:
          'Yes. Cancel any time from your Settings page — no phone calls, no retention friction. You keep access until the end of your billing period, then drop to the free Noob tier. Monthly plans cancel at month-end. Annual plans cancel at the end of the paid year (no partial-year refunds, but you keep what you paid for).',
      },
      {
        q: "What's the difference between monthly and annual billing?",
        a: 'Monthly is pay-as-you-go. Annual is billed once upfront — Chad annual is $288/year versus $360 on monthly ($72 saved), GigaChad annual is $948/year versus $1,188 on monthly ($240 saved). Switch any time from Settings.',
        aPlain:
          'Monthly is pay-as-you-go. Annual is billed once upfront — Chad annual is $288/year versus $360 on monthly ($72 saved), GigaChad annual is $948/year versus $1,188 on monthly ($240 saved). Switch any time from Settings.',
      },
      {
        q: 'Do you charge per location?',
        a: "Ominvo is built for single-location small businesses — one Google Business Profile per account. Multi-location support is on the post-launch roadmap. If you run 2+ locations today, email us at support@ominvo.com and tell us what you need.",
        aPlain:
          'Ominvo is built for single-location small businesses — one Google Business Profile per account. Multi-location support is on the post-launch roadmap. If you run 2+ locations today, email us at support@ominvo.com and tell us what you need.',
      },
      {
        q: 'Do you offer refunds?',
        a: "No prorated refunds on cancellation — you keep access until the end of your paid period. If Ominvo charged in error or a paid feature genuinely didn't work, email support@ominvo.com and it'll be handled case by case.",
        aPlain:
          "No prorated refunds on cancellation — you keep access until the end of your paid period. If Ominvo charged in error or a paid feature genuinely didn't work, email support@ominvo.com and it'll be handled case by case.",
      },
      {
        q: 'What payment methods do you accept?',
        a: 'Credit and debit cards via Stripe. No PayPal, no invoicing for individual plans right now.',
        aPlain:
          'Credit and debit cards via Stripe. No PayPal, no invoicing for individual plans right now.',
      },
      {
        q: 'Does the price go up after I sign up?',
        a: 'Your rate is locked at signup. If pricing changes for new customers later, existing subscriptions keep their original rate.',
        aPlain:
          'Your rate is locked at signup. If pricing changes for new customers later, existing subscriptions keep their original rate.',
      },
      {
        q: 'Is there a setup fee?',
        a: 'No. The listed monthly or annual price is the full cost — no onboarding charge, no setup fee.',
        aPlain:
          'No. The listed monthly or annual price is the full cost — no onboarding charge, no setup fee.',
      },
      {
        q: 'What happens if my card payment fails?',
        a: 'Stripe retries automatically over several days, with an email on each attempt. After repeated failures the account drops to the free Noob tier until payment is updated.',
        aPlain:
          'Stripe retries automatically over several days, with an email on each attempt. After repeated failures the account drops to the free Noob tier until payment is updated.',
      },
    ],
  },
  {
    id: 'google',
    label: 'Google Business Profile',
    items: [
      {
        q: 'Do I need a Google Business Profile?',
        a: "Yes. Ominvo connects to your Google Business Profile (GBP) to pull reviews and post replies. If you don't have one yet, set it up at business.google.com — it's free and takes about 15 minutes. Then connect it during onboarding.",
        aPlain:
          "Yes. Ominvo connects to your Google Business Profile (GBP) to pull reviews and post replies. If you don't have one yet, set it up at business.google.com — it's free and takes about 15 minutes. Then connect it during onboarding.",
      },
      {
        q: 'How does Ominvo connect to Google?',
        a: "Through Google's official OAuth flow. You log in on Google's own login page (we never see your password), approve the permissions Ominvo needs, and you're connected. The same flow Gmail third-party apps use.",
        aPlain:
          "Through Google's official OAuth flow. You log in on Google's own login page (we never see your password), approve the permissions Ominvo needs, and you're connected. The same flow Gmail third-party apps use.",
      },
      {
        q: 'What permissions does Ominvo need?',
        a: "Read access to your reviews and business profile, and write access to post replies you've approved. Nothing else. We can't post photos, change your business hours, or modify anything else on your listing. You can revoke access from your Google account settings at any time.",
        aPlain:
          "Read access to your reviews and business profile, and write access to post replies you've approved. Nothing else. We can't post photos, change your business hours, or modify anything else on your listing. You can revoke access from your Google account settings at any time.",
      },
      {
        q: 'Will Ominvo change anything on my Google listing?',
        a: "No. The only thing Ominvo posts is review replies you've approved. We never edit your business hours, photos, description, address, or any other listing details. Read everything else, write replies only.",
        aPlain:
          "No. The only thing Ominvo posts is review replies you've approved. We never edit your business hours, photos, description, address, or any other listing details. Read everything else, write replies only.",
      },
      {
        q: 'Can Ominvo post replies automatically?',
        a: 'Not by default. Every AI-drafted reply lands in your dashboard for review — you approve, edit, or discard before it goes live. Auto-post is an opt-in feature on the GigaChad tier with per-rating rules, so you can auto-post 5-star replies and manually review the rest.',
        aPlain:
          'Not by default. Every AI-drafted reply lands in your dashboard for review — you approve, edit, or discard before it goes live. Auto-post is an opt-in feature on the GigaChad tier with per-rating rules, so you can auto-post 5-star replies and manually review the rest.',
      },
      {
        q: 'What if I manage multiple Google Business Profile locations?',
        a: "Ominvo is built for single-location businesses right now. Multi-location support isn't available at launch.",
        aPlain:
          "Ominvo is built for single-location businesses right now. Multi-location support isn't available at launch.",
      },
      {
        q: 'Can I disconnect my Google Business Profile later?',
        a: 'Yes, from Settings, any time. Disconnecting stops new reviews from syncing in, but existing data stays in your account.',
        aPlain:
          'Yes, from Settings, any time. Disconnecting stops new reviews from syncing in, but existing data stays in your account.',
      },
      {
        q: 'Does Ominvo see reviews from other platforms like Yelp or Facebook?',
        a: "No. Google Business Profile only — that's the entire scope of the product today.",
        aPlain:
          "No. Google Business Profile only — that's the entire scope of the product today.",
      },
      {
        q: "What if I don't have a Google Business Profile yet?",
        a: "You'll need one before Ominvo can connect to anything. Creating one is free, directly through Google.",
        aPlain:
          "You'll need one before Ominvo can connect to anything. Creating one is free, directly through Google.",
      },
      {
        q: 'Will switching my Google Business Profile category or details break the connection?',
        a: "No — Ominvo reads from your profile, it doesn't lock it. Update your profile on Google's side any time without affecting your Ominvo account.",
        aPlain:
          "No — Ominvo reads from your profile, it doesn't lock it. Update your profile on Google's side any time without affecting your Ominvo account.",
      },
    ],
  },
  {
    id: 'ai-replies',
    label: 'AI replies',
    items: [
      {
        q: 'How does the AI write replies?',
        a: (
          <>
            Each reply is generated by Anthropic&apos;s Claude model using the review text, your
            business name, your industry, and an optional tone profile you set during onboarding. The
            result is a draft — send as-is, edit, or rewrite. More on the{' '}
            <Link href="/features/ai-replies" className="text-[#F5B84B] hover:underline">
              AI Replies feature page
            </Link>
            .
          </>
        ),
        aPlain:
          "Each reply is generated by Anthropic's Claude model using the review text, your business name, your industry, and an optional tone profile you set during onboarding. The result is a draft — send as-is, edit, or rewrite. More on the AI Replies feature page at ominvo.com/features/ai-replies.",
      },
      {
        q: 'Do the replies sound robotic?',
        a: 'No. Claude writes in natural, business-appropriate language — not the wooden “Thank you for your kind words!” template you’ve seen from older tools. You set the tone (warm, professional, playful) during onboarding, and you can always edit before sending.',
        aPlain:
          'No. Claude writes in natural, business-appropriate language — not the wooden "Thank you for your kind words!" template you\'ve seen from older tools. You set the tone (warm, professional, playful) during onboarding, and you can always edit before sending.',
      },
      {
        q: 'Can Google penalize me for using AI replies?',
        a: "Google's policy targets content, not source. As long as replies are genuine, non-spammy, and you've reviewed them before posting, there's no penalty. Ominvo never auto-spams identical replies — each draft is unique to that review. This is industry-standard practice now.",
        aPlain:
          "Google's policy targets content, not source. As long as replies are genuine, non-spammy, and you've reviewed them before posting, there's no penalty. Ominvo never auto-spams identical replies — each draft is unique to that review. This is industry-standard practice now.",
      },
      {
        q: 'Can I train the AI on my voice?',
        a: 'On Chad and GigaChad, yes. Set a tone profile during onboarding or anytime in Settings — describe your brand voice, give example replies you like, set rules (“never apologize for prices,” “always end with the owner’s name”). Future replies match.',
        aPlain:
          'On Chad and GigaChad, yes. Set a tone profile during onboarding or anytime in Settings — describe your brand voice, give example replies you like, set rules ("never apologize for prices," "always end with the owner\'s name"). Future replies match.',
      },
      {
        q: 'How many AI replies do I get?',
        a: (
          <>
            Noob: 5 per month. Lifetime: 50 per month. Chad and GigaChad have no monthly limit —
            they&apos;re subject to hourly and daily ceilings (Chad 50/hour and 200/day, GigaChad
            80/hour and 500/day) that exist to stop automated abuse. A normal single-location
            business — even with 100+ reviews a month — never comes close. Full detail on the{' '}
            <Link href="/help/billing/usage-limits-and-rate-caps" className="text-[#F5B84B] hover:underline">
              usage limits page
            </Link>
            .
          </>
        ),
        aPlain:
          'Noob: 5 per month. Lifetime: 50 per month. Chad and GigaChad have no monthly limit — they are subject to hourly and daily ceilings (Chad 50/hour and 200/day, GigaChad 80/hour and 500/day) that exist to stop automated abuse. A normal single-location business — even with 100+ reviews a month — never comes close. Full detail on the usage limits page at /help/billing/usage-limits-and-rate-caps.',
      },
      {
        q: 'Can I turn off AI replies and write my own from scratch?',
        a: "Yes. The AI drafts a starting point, but every reply is editable before it's used — nothing posts without you reviewing it first.",
        aPlain:
          "Yes. The AI drafts a starting point, but every reply is editable before it's used — nothing posts without you reviewing it first.",
      },
      {
        q: 'What happens if the AI writes something inaccurate or inappropriate?',
        a: "You review and edit every draft before it goes anywhere — the AI never posts automatically. If a draft is off, edit it or write your own; nothing reaches Google without your approval.",
        aPlain:
          "You review and edit every draft before it goes anywhere — the AI never posts automatically. If a draft is off, edit it or write your own; nothing reaches Google without your approval.",
      },
      {
        q: 'Does the AI see my actual menu, services, or staff names?',
        a: 'Not currently. Replies are generated from the review text and your business type — no uploaded context yet. Personalized context is on the roadmap post-launch.',
        aPlain:
          'Not currently. Replies are generated from the review text and your business type — no uploaded context yet. Personalized context is on the roadmap post-launch.',
      },
      {
        q: 'Do unused AI replies roll over to next month?',
        a: "No. Reply allowances reset monthly and don't carry over — Noob's 5/month resets on the same cycle each month.",
        aPlain:
          "No. Reply allowances reset monthly and don't carry over — Noob's 5/month resets on the same cycle each month.",
      },
      {
        q: "Can I see past replies I've sent?",
        a: "Yes, every reply you've sent is in your review history on the dashboard, searchable by reviewer or date.",
        aPlain:
          "Yes, every reply you've sent is in your review history on the dashboard, searchable by reviewer or date.",
      },
    ],
  },
  {
    id: 'tiers',
    label: 'Tiers & upgrades',
    items: [
      {
        q: "What's the difference between Chad and GigaChad?",
        a: (
          <>
            Chad covers everything most single-location businesses need: unlimited AI replies, instant
            alerts (email + browser push), the full analytics dashboard, and alert preferences.
            GigaChad adds smart filters (auto-sort by rating, sentiment, urgency), competitor tracking
            (up to 5 nearby competitors), QR-code review generation, and team invites (up to 3
            teammates). Full breakdown on the{' '}
            <Link href="/pricing" className="text-[#F5B84B] hover:underline">
              pricing page
            </Link>
            .
          </>
        ),
        aPlain:
          'Chad covers everything most single-location businesses need: unlimited AI replies, instant alerts (email + browser push), the full analytics dashboard, and alert preferences. GigaChad adds smart filters (auto-sort by rating, sentiment, urgency), competitor tracking (up to 5 nearby competitors), QR-code review generation, and team invites (up to 3 teammates). Full breakdown on the pricing page at ominvo.com/pricing.',
      },
      {
        q: 'Can I switch tiers?',
        a: 'Yes, any time, both directions. Upgrade from Settings — billing prorates to the day. Downgrade also from Settings — you keep your current tier until the end of the billing period, then drop to the new one.',
        aPlain:
          'Yes, any time, both directions. Upgrade from Settings — billing prorates to the day. Downgrade also from Settings — you keep your current tier until the end of the billing period, then drop to the new one.',
      },
      {
        q: 'Will I outgrow the free plan?',
        a: 'Probably, if you get more than 5 new reviews a month and want every one of them answered. Noob is built as a real long-term option for very-low-volume operators, not as a 14-day trial. When you outgrow it, Chad is the next step.',
        aPlain:
          'Probably, if you get more than 5 new reviews a month and want every one of them answered. Noob is built as a real long-term option for very-low-volume operators, not as a 14-day trial. When you outgrow it, Chad is the next step.',
      },
      {
        q: 'What happens to my data if I downgrade from GigaChad to Chad?',
        a: 'Nothing is deleted. GigaChad-only features (like Smart Filters or Competitor Tracking) become inaccessible until you upgrade again, but your review history and reply data stay intact.',
        aPlain:
          'Nothing is deleted. GigaChad-only features (like Smart Filters or Competitor Tracking) become inaccessible until you upgrade again, but your review history and reply data stay intact.',
      },
      {
        q: 'Is there a trial for Chad or GigaChad?',
        a: "Not currently — Noob itself functions as an indefinite free trial-equivalent. You can use it as long as you want before deciding to upgrade.",
        aPlain:
          "Not currently — Noob itself functions as an indefinite free trial-equivalent. You can use it as long as you want before deciding to upgrade.",
      },
      {
        q: 'Can I have a team member with a different tier than the account owner?',
        a: 'No. Tier applies at the business level, not per-user. Every team member shares whatever tier the business account is on.',
        aPlain:
          'No. Tier applies at the business level, not per-user. Every team member shares whatever tier the business account is on.',
      },
      {
        q: 'Do you offer annual discounts on Noob?',
        a: "Noob is free, so there's no billing cycle to discount. Annual pricing only applies to Chad and GigaChad.",
        aPlain:
          "Noob is free, so there's no billing cycle to discount. Annual pricing only applies to Chad and GigaChad.",
      },
      {
        q: "What's the actual dollar difference between Chad and GigaChad over a year?",
        a: 'Chad annual is $288/year. GigaChad annual is $948/year. The $660/year gap buys Smart Filters, Competitor Tracking, Review Generation, and team invites.',
        aPlain:
          'Chad annual is $288/year. GigaChad annual is $948/year. The $660/year gap buys Smart Filters, Competitor Tracking, Review Generation, and team invites.',
      },
    ],
  },
  {
    id: 'launch',
    label: 'Launch & access',
    items: [
      {
        q: 'When does Ominvo launch?',
        a: (
          <>
            Public launch is August 10, 2026. Beta access opens July 23, 2026 for waitlist members.{' '}
            <Link href="/signup" className="text-[#F5B84B] hover:underline">
              Sign up
            </Link>{' '}
            to get an invite when beta opens.
          </>
        ),
        aPlain:
          'Public launch is August 10, 2026. Beta access opens July 23, 2026 for waitlist members. Join the waitlist at ominvo.com/waitlist to get an invite when beta opens.',
      },
      {
        q: 'Why is there a waitlist?',
        a: "Two reasons. Google Business Profile API approval lands around July 23, 2026 — until then, the live review-pulling integration is gated by Google. And we want to onboard the first batch of users one-by-one so we can catch issues fast and ship fixes same day. The waitlist sequences that.",
        aPlain:
          "Two reasons. Google Business Profile API approval lands around July 23, 2026 — until then, the live review-pulling integration is gated by Google. And we want to onboard the first batch of users one-by-one so we can catch issues fast and ship fixes same day. The waitlist sequences that.",
      },
      {
        q: 'I signed up — when do I actually get access?',
        a: "If you're on the waitlist, expect an invite email between July 23 and August 10. Public access for everyone opens August 10.",
        aPlain:
          "If you're on the waitlist, expect an invite email between July 23 and August 10. Public access for everyone opens August 10.",
      },
      {
        q: 'Is the waitlist first-come-first-served?',
        a: 'Cohorts are released in batches rather than strict signup order — exact timing depends on capacity at each stage.',
        aPlain:
          'Cohorts are released in batches rather than strict signup order — exact timing depends on capacity at each stage.',
      },
      {
        q: 'Will waitlist members get a discount at launch?',
        a: 'Pricing is the same for everyone at launch — no separate waitlist tier or discount code.',
        aPlain:
          'Pricing is the same for everyone at launch — no separate waitlist tier or discount code.',
      },
      {
        q: 'Can I use Ominvo before the official launch date?',
        a: "Some waitlist members are invited into early access ahead of August 10 — if that applies to you, you'll get an email with instructions.",
        aPlain:
          "Some waitlist members are invited into early access ahead of August 10 — if that applies to you, you'll get an email with instructions.",
      },
      {
        q: "What happens to my waitlist spot if I don't respond to the invite email right away?",
        a: "Your spot doesn't expire from a delayed response — reply whenever you're ready to get started.",
        aPlain:
          "Your spot doesn't expire from a delayed response — reply whenever you're ready to get started.",
      },
      {
        q: 'Is Ominvo available outside the US?',
        a: "Not at launch. Ominvo is built and priced for US single-location small businesses; international support isn't on the near-term roadmap.",
        aPlain:
          "Not at launch. Ominvo is built and priced for US single-location small businesses; international support isn't on the near-term roadmap.",
      },
    ],
  },
  {
    id: 'security',
    label: 'Data & security',
    items: [
      {
        q: 'Is my data safe?',
        a: (
          <>
            Yes. All data is stored in Supabase (Postgres) with row-level security — every row is
            gated by your business ID, so other users physically cannot see your data. Auth uses
            Supabase SSO with optional Google OAuth, and the database runs in a private, encrypted
            environment. Full details on the{' '}
            <Link href="/security" className="text-[#F5B84B] hover:underline">
              security page
            </Link>
            .
          </>
        ),
        aPlain:
          'Yes. All data is stored in Supabase (Postgres) with row-level security — every row is gated by your business ID, so other users physically cannot see your data. Auth uses Supabase SSO with optional Google OAuth, and the database runs in a private, encrypted environment. Full details on the security page at ominvo.com/security.',
      },
      {
        q: 'Do you sell my data?',
        a: (
          <>
            No, never. Ominvo&apos;s revenue is 100% subscription. We don&apos;t sell, share, or
            monetize your review data, customer data, or business information. The{' '}
            <Link href="/privacy" className="text-[#F5B84B] hover:underline">
              privacy policy
            </Link>{' '}
            has the legal version.
          </>
        ),
        aPlain:
          "No, never. Ominvo's revenue is 100% subscription. We don't sell, share, or monetize your review data, customer data, or business information. The privacy policy at ominvo.com/privacy has the legal version.",
      },
      {
        q: 'What happens to my data if I cancel?',
        a: "You keep it. After cancellation, your account moves to the free Noob tier — your dashboard, history, and reply archive stay intact. If you want a full account deletion (everything wiped), email support@ominvo.com and we'll execute within 7 days.",
        aPlain:
          "You keep it. After cancellation, your account moves to the free Noob tier — your dashboard, history, and reply archive stay intact. If you want a full account deletion (everything wiped), email support@ominvo.com and we'll execute within 7 days.",
      },
      {
        q: 'Are you GDPR / CCPA compliant?',
        a: 'Yes. Ominvo targets US-based small businesses but the platform is built to GDPR and CCPA standards — data access requests, deletion requests, and data export are all honored. Email support@ominvo.com to file any request.',
        aPlain:
          'Yes. Ominvo targets US-based small businesses but the platform is built to GDPR and CCPA standards — data access requests, deletion requests, and data export are all honored. Email support@ominvo.com to file any request.',
      },
      {
        q: 'Do you store my Google password?',
        a: "No. Google authentication happens through Google's own OAuth flow — Ominvo never sees or stores your Google password.",
        aPlain:
          "No. Google authentication happens through Google's own OAuth flow — Ominvo never sees or stores your Google password.",
      },
      {
        q: "Is my payment information stored on Ominvo's servers?",
        a: 'No. Stripe handles and stores all payment data. Ominvo never has direct access to your card number.',
        aPlain:
          'No. Stripe handles and stores all payment data. Ominvo never has direct access to your card number.',
      },
      {
        q: 'Who at Ominvo can see my review data?',
        a: "Only the founder, for support and debugging purposes. There's no separate sales or support team with database access at this stage.",
        aPlain:
          "Only the founder, for support and debugging purposes. There's no separate sales or support team with database access at this stage.",
      },
      {
        q: 'Is AI reply content used to train any AI models?',
        a: "No. Anthropic's API terms (the AI provider Ominvo uses) exclude API data from model training by default.",
        aPlain:
          "No. Anthropic's API terms (the AI provider Ominvo uses) exclude API data from model training by default.",
      },
      {
        q: 'What happens to my data if Ominvo shuts down?',
        a: "There's no current plan to shut down, but if that ever changed, customers would get advance notice and an export option before any data deletion.",
        aPlain:
          "There's no current plan to shut down, but if that ever changed, customers would get advance notice and an export option before any data deletion.",
      },
    ],
  },
  {
    id: 'support',
    label: 'Support',
    items: [
      {
        q: 'How do I get help?',
        a: (
          <>
            Three options. Browse the{' '}
            <Link href="/help" className="text-[#F5B84B] hover:underline">
              Help Center
            </Link>{' '}
            — 15 articles across 5 categories cover the most common questions. Email{' '}
            <a href="mailto:support@ominvo.com" className="text-[#F5B84B] hover:underline">
              support@ominvo.com
            </a>{' '}
            — replies within one business day during launch month, faster after. In-app chat is on
            the post-launch roadmap.
          </>
        ),
        aPlain:
          'Three options. Browse the Help Center at ominvo.com/help — 15 articles across 5 categories cover the most common questions. Email support@ominvo.com — replies within one business day during launch month, faster after. In-app chat is on the post-launch roadmap.',
      },
      {
        q: 'Do you offer phone support?',
        a: 'Not yet. Solo founder, no call center — email gets you a fast, detailed answer from the person who built the product. Phone support comes with later scaling.',
        aPlain:
          'Not yet. Solo founder, no call center — email gets you a fast, detailed answer from the person who built the product. Phone support comes with later scaling.',
      },
      {
        q: "What's your typical response time?",
        a: 'No formal SLA at this stage — as a solo-founder operation, expect a personal reply, typically within a business day or two.',
        aPlain:
          'No formal SLA at this stage — as a solo-founder operation, expect a personal reply, typically within a business day or two.',
      },
      {
        q: 'Is support different for Noob vs paid tiers?',
        a: 'No. Every tier gets the same support channel and the same founder on the other end.',
        aPlain:
          'No. Every tier gets the same support channel and the same founder on the other end.',
      },
      {
        q: 'Can I request a feature?',
        a: 'Yes — the support form and the changelog both exist partly because of user feedback. No guarantee on timeline, but every request gets read.',
        aPlain:
          'Yes — the support form and the changelog both exist partly because of user feedback. No guarantee on timeline, but every request gets read.',
      },
      {
        q: 'Do you have a community or forum?',
        a: 'Not yet. Support is currently direct, one-to-one via the support form.',
        aPlain:
          'Not yet. Support is currently direct, one-to-one via the support form.',
      },
      {
        q: 'What information should I include when reporting a bug?',
        a: 'What you expected to happen, what actually happened, and what page or action triggered it. Screenshots help a lot.',
        aPlain:
          'What you expected to happen, what actually happened, and what page or action triggered it. Screenshots help a lot.',
      },
    ],
  },
]

const FAQ_JSON_LD = {
  '@context': 'https://schema.org',
  '@type': 'FAQPage',
  mainEntity: SECTIONS.flatMap(section =>
    section.items.map(item => ({
      '@type': 'Question',
      name: item.q,
      acceptedAnswer: {
        '@type': 'Answer',
        text: item.aPlain,
      },
    }))
  ),
}

export default function FaqPage() {
  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <SiteHeader />

      {/* HERO */}
      <section className="px-4 sm:px-6 md:px-12 pt-20 sm:pt-28 pb-12 sm:pb-16">
        <div className="max-w-4xl mx-auto text-center">
          <p className="text-xs uppercase tracking-[0.18em] text-[#F5B84B] font-medium mb-4">FAQ</p>
          <h1
            className="font-serif text-4xl sm:text-5xl md:text-6xl leading-tight mb-5"
            style={GRADIENT_HEADING}
          >
            Frequently asked questions
          </h1>
          <p className="text-gray-400 text-base sm:text-lg max-w-2xl mx-auto">
            Everything you need to know about Ominvo — pricing, Google connection, AI replies, launch, and security.
          </p>
        </div>
      </section>

      {/* JUMP LINKS */}
      <div className="px-4 sm:px-6 md:px-12 pb-10">
        <div className="max-w-5xl mx-auto flex flex-wrap gap-2 justify-center">
          {SECTIONS.map(section => (
            <a
              key={section.id}
              href={`#${section.id}`}
              className="px-4 py-1.5 rounded-full border border-white/[0.12] text-sm text-gray-400 hover:text-white hover:border-white/30 transition-colors"
            >
              {section.label}
            </a>
          ))}
        </div>
      </div>

      {GOLD_DIVIDER}

      {/* SECTIONS */}
      <div className="px-4 sm:px-6 md:px-12 py-16">
        <div className="max-w-5xl mx-auto space-y-16">
          {SECTIONS.map(section => (
            <section key={section.id} id={section.id}>
              <h2 className="font-serif text-2xl sm:text-3xl mb-6" style={GRADIENT_HEADING}>
                {section.label}
              </h2>
              <div className="space-y-2">
                {section.items.map((item, i) => (
                  <details
                    key={i}
                    className="group bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden"
                  >
                    <summary className="flex items-center justify-between px-6 py-4 cursor-pointer list-none select-none text-white font-medium text-sm sm:text-base hover:bg-white/[0.02] transition-colors [&::-webkit-details-marker]:hidden">
                      <span>{item.q}</span>
                      <span className="ml-4 flex-shrink-0 w-5 h-5 rounded-full border border-white/20 flex items-center justify-center text-gray-400 transition-transform duration-200 group-open:rotate-180">
                        <svg width="10" height="10" viewBox="0 0 10 10" fill="none">
                          <path d="M1 3l4 4 4-4" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
                        </svg>
                      </span>
                    </summary>
                    <div className="px-6 pb-5 pt-2 text-sm text-gray-400 leading-relaxed border-t border-white/[0.06]">
                      {item.a}
                    </div>
                  </details>
                ))}
              </div>
            </section>
          ))}
        </div>
      </div>

      {GOLD_DIVIDER}

      {/* CTA */}
      <section className="px-4 sm:px-6 md:px-12 py-16 sm:py-20">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="font-serif text-2xl sm:text-3xl mb-4" style={GRADIENT_HEADING}>
            Still have questions?
          </h2>
          <p className="text-gray-400 text-base mb-8">
            Email{' '}
            <a href="mailto:support@ominvo.com" className="text-[#F5B84B] hover:underline">
              support@ominvo.com
            </a>{' '}
            — replies within one business day.
          </p>
          <Link
            href="/signup"
            className="inline-block bg-[#F5B84B] text-black rounded-full px-7 py-3.5 text-sm font-bold hover:bg-[#e5a93b] transition-colors"
          >
            Sign up
          </Link>
        </div>
      </section>

      {/* SECONDARY CTA */}
      <section className="px-4 sm:px-6 md:px-12 pb-16 sm:pb-20">
        <div className="max-w-3xl mx-auto text-center">
          <p className="text-gray-300 text-base mb-6">Need more help?</p>
          <Link
            href="/help"
            className="inline-block border border-white/20 text-gray-300 hover:text-white hover:border-white/40 rounded-full px-6 py-2.5 text-sm font-medium transition-colors"
          >
            Click here
          </Link>
        </div>
      </section>

      <SiteFooter />

      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(FAQ_JSON_LD) }}
      />
    </div>
  )
}
