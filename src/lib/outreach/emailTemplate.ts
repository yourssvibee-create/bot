type BuildOutreachEmailArgs = {
  business_name: string
  star_rating: number
  drafted_reply: string
}

export function buildOutreachEmail({ business_name, star_rating, drafted_reply }: BuildOutreachEmailArgs): {
  subject: string
  body: string
} {
  const subject = `Google review of ${business_name} — quick note`

  const body = `Hi,

${business_name} has a ${star_rating}-star review that hasn't been replied to. Not a criticism — most owners can't check Google every day. That's the whole point.

We built Ominvo for exactly this. Here's what it drafted for that review, in about 10 seconds:

---
${drafted_reply}
---

Free tier is 10 reviews and 5 AI replies a month, no card. $30/mo when you're ready — the equivalent Birdeye plan is $349/mo per location.

If it's useful: https://ominvo.com/waitlist

If not, no follow-up.

— ND, Ominvo`

  return { subject, body }
}
