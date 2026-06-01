# OMINVO PANIC PLAYBOOK

**This is the runbook for the worst day. Read it once now while you're calm so the steps live in your head.**

Last updated: 2026-06-01 (Day 25)
Maintainer: ND

---

## BEFORE YOU ROTATE ANYTHING — STAY CALM

1. **Confirm the breach before reacting.** A weird charge ≠ key leaked. Check the source.
2. **Take a screenshot** of the alert / suspicious activity before changing anything. You'll want forensics later.
3. **Note the time** in UTC. Stripe, Anthropic, and Supabase logs are all UTC.
4. **Open a notes file** and log every action you take, timestamped. Future-you needs this.

---

## SCENARIO 1: Anthropic API key leaked / runaway usage

**Signal:** Email from Anthropic saying you've crossed 50% or 80% of monthly spend. Or weird cost spike on the console dashboard.

**Steps:**
1. Open https://console.anthropic.com/settings/keys
2. **Revoke** the current ANTHROPIC_API_KEY immediately
3. **Create** a new API key with the same name
4. Open Vercel → ominvo project → Settings → Environment Variables
5. **Update** ANTHROPIC_API_KEY value, save for Production + Preview
6. **Redeploy** from Vercel dashboard (Deployments → latest → Redeploy) OR push any commit to master
7. Update `.env.local` with new key (for future local work)
8. Verify on https://ominvo.com/reviews by drafting one reply
9. Watch the Anthropic console for next 30 min — usage should flatline at zero new spend
10. Set monthly cap to $50 temporarily until you understand the breach

**Damage cap:** $200/month per console settings. Worst case: lose $200.

---

## SCENARIO 2: Stripe secret key leaked

**Signal:** Unexpected charges, refunds, or new customer creation events you didn't initiate. Stripe will also email if they detect the key on GitHub.

**Steps:**
1. Open https://dashboard.stripe.com/test/apikeys (or /apikeys for live mode)
2. **Roll** the STRIPE_SECRET_KEY (Stripe lets you keep both old + new for 12 hours during rotation)
3. Open Vercel → ominvo project → Settings → Environment Variables
4. **Update** STRIPE_SECRET_KEY, save for Production + Preview
5. **Redeploy** from Vercel
6. Update `.env.local`
7. Check https://dashboard.stripe.com/payments for any unauthorized charges in the last 24h
8. If unauthorized charges exist: refund them from Stripe dashboard immediately
9. Once new key is live and working, **expire** the old key in Stripe dashboard
10. Email Stripe support if any fraudulent activity: support@stripe.com

**Damage cap:** Test mode = $0 (no real money). Live mode = whatever fraud was done before you noticed.

---

## SCENARIO 3: Supabase service role key leaked

**This is the worst one.** Service role bypasses ALL RLS. Attacker can read/write/delete anything.

**Signal:** Mysterious database changes. Users you didn't create. Rows you didn't insert. Tier upgrades you didn't make.

**Steps:**
1. Open https://supabase.com/dashboard/project/ehnctfsmqowfuahnwsor/settings/api
2. **Reset** the service_role JWT secret (this invalidates ALL service role keys)
3. **Copy** the new service_role key
4. Open Vercel → Environment Variables → update SUPABASE_SERVICE_ROLE_KEY for Production + Preview
5. **Redeploy** from Vercel
6. Update `.env.local`
7. Open Supabase → SQL Editor → run:
```sql
   SELECT id, email, created_at FROM auth.users ORDER BY created_at DESC LIMIT 50;
   SELECT id, name, subscription_tier, created_at FROM businesses ORDER BY created_at DESC LIMIT 50;
```
8. **Diff against your last known good list.** Any unknown accounts → delete them.
9. Check `tier_history` for any `admin_override` entries you didn't make
10. If real damage: restore from Supabase backup (Pro plan only — Known Issue #27)

**Damage cap:** Full database compromise possible. Recovery depends on backups.

---

## SCENARIO 4: Google OAuth secret leaked

**Signal:** Users getting unexpected OAuth consent screens. Sign-in failures.

**Steps:**
1. Open https://console.cloud.google.com/apis/credentials
2. Find the OAuth 2.0 Client ID for Ominvo
3. **Reset Client Secret**
4. Open Supabase → Authentication → Providers → Google
5. **Update** the Client Secret field with the new value
6. Save
7. Test login at https://ominvo.com/login → Continue with Google
8. Update `.env.local` with new GOOGLE_CLIENT_SECRET (Client ID stays the same)

**Damage cap:** Sign-in disruption. No data leak possible from OAuth secret alone.

---

## SCENARIO 5: Resend API key leaked

**Signal:** Unexpected emails sent from alerts@ominvo.com. Resend daily count climbing without your action.

**Steps:**
1. Open https://resend.com/api-keys
2. **Delete** the leaked key
3. **Create** a new API key, full access
4. Open Vercel → update RESEND_API_KEY for Production + Preview
5. **Redeploy**
6. Update `.env.local`
7. Check Resend dashboard for outbound emails in the last 24h that you didn't trigger
8. If spam was sent: flag to Resend support to protect domain reputation

**Damage cap:** Free tier (100/day) = bounded automatically. Worst case: 100 spam emails sent from your domain.

---

## SCENARIO 6: GitHub access compromised

**Signal:** Commits you didn't make. New collaborators you didn't add. Code changes mysteriously appearing.

**Steps:**
1. Open https://github.com/settings/security
2. **Revoke all sessions** except current
3. **Reset Gmail password** (since GitHub uses your Gmail for recovery) — see Scenario 7 if Gmail itself is compromised
4. Check https://github.com/settings/tokens — revoke any personal access tokens you don't recognize
5. Check https://github.com/nishantaduttaa-collab/ominvo/settings/access — remove any unexpected collaborators
6. Check https://github.com/nishantaduttaa-collab/ominvo/settings/keys → remove unknown deploy keys
7. **Audit recent commits**: `git log --all --since="48 hours ago"` — any unknown SHAs → force-revert
8. If repo was made public temporarily: rotate ALL secrets (this playbook from top to bottom)

**Damage cap:** If anyone forked the repo while it was compromised, all secrets in env config they pulled are leaked. Rotate everything.

---

## SCENARIO 7: Full Gmail account takeover (nishantaduttaa@gmail.com)

**This is the boss-level scenario.** Your Gmail controls EVERYTHING — Supabase, Vercel, Stripe, Cloudflare, GitHub, Resend, Anthropic, Google Business Profile.

**Signal:** You can't log into Gmail. Or you're logged in but see emails / activity you didn't make.

**Steps:**
1. Go to https://accounts.google.com/signin/v2/usernamerecovery — recover account
2. Use your 2FA phone, authenticator app, OR passkey
3. Once back in: https://myaccount.google.com/security → **Recent security activity** → revoke any sessions you don't recognize
4. **Change password** immediately
5. **Regenerate** the authenticator app secret (replaces existing tokens)
6. **Then rotate every secret in the chain** — every scenario above (1-6), in order
7. **Then audit every connected app**: https://myaccount.google.com/permissions — revoke anything unknown
8. **Then audit Google Business Profile**: dashboard.google.com → no rogue managers added

**Damage cap:** Catastrophic. This is the bear trap. Sleep with passkey + authenticator app on phone. Never click recovery links from email (the attacker controls your email).

---

## CONTACTS (have these ready)

- **Anthropic support:** support@anthropic.com (slow, but eventually responsive)
- **Stripe support:** support@stripe.com (fast, 24/7)
- **Supabase support:** https://supabase.com/dashboard/support (Pro plan = faster)
- **Vercel support:** https://vercel.com/help
- **Cloudflare support:** dash.cloudflare.com → Support
- **Google Cloud support:** depends on plan (Free tier = community forums only)
- **Resend support:** support@resend.com

---

## WHAT YOU NEED OUTSIDE THIS REPO

Copies of this playbook in places that survive a compromise of D:\ominvo:

1. **Google Doc** in your Gmail Drive (2FA-protected)
2. **Printed copy** stored somewhere physical (worst case scenario)
3. **iOS/Android Notes** synced to your phone

**Reminder: secrets themselves are NOT in this file.** Only the recovery process. Don't add real keys here.

---

## POST-INCIDENT CHECKLIST

After any rotation, before considering it "done":

- [ ] All env vars updated in Vercel (Production + Preview)
- [ ] `.env.local` updated for future local work
- [ ] Latest deploy verified successful on Vercel
- [ ] One real user flow tested end-to-end (login + draft reply OR signup)
- [ ] No errors in Vercel runtime logs for last 30 min
- [ ] Wrote a 5-line postmortem: what happened, how detected, what rotated, root cause if known
- [ ] Filed root cause as a Known Issue if it points to a code/config gap

---

## REGULAR DRILLS

Run a tabletop drill once per quarter:
- Pick a random scenario
- Walk through the steps WITHOUT actually rotating
- Time yourself
- Note anything unclear → update this playbook

**Last drill: NEVER. Schedule one for late June 2026.**
