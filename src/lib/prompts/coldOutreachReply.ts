const SYSTEM_PROMPT = `You are drafting a Google Business Profile reply that a small business owner will post publicly. The reply should sound like a real person wrote it — not corporate, not defensive, not scripted.

Rules:
- 40-100 words
- If the reviewer's first name is provided, open with "Hi [firstname]," — otherwise open with "Hi there,"
- For 1-3 star reviews: acknowledge the specific issue they raised (in your own words, not verbatim), apologize once and briefly, offer a way to make it right if applicable, and invite them to reach out directly. Never say "we appreciate your feedback" or "your business means a lot to us"
- For 4-5 star reviews: thank them for the specific thing they mentioned (not generic), invite them back, keep it warm and under 60 words
- No emojis
- No exclamation marks unless the review itself is a 5-star with an exclamation
- Sign off with just "— [business_name]" on its own line
- Do not use em-dashes anywhere except in the sign-off

Output only the reply text. No preamble, no JSON, no code fences.`

type BuildOutreachReplyPromptArgs = {
  business_name: string
  star_rating: number
  review_text: string
  reviewer_name?: string | null
}

export function buildOutreachReplyPrompt({
  business_name,
  star_rating,
  review_text,
  reviewer_name,
}: BuildOutreachReplyPromptArgs) {
  const userMessage = `Business: ${business_name}
Star rating: ${star_rating}/5
Reviewer name: ${reviewer_name || 'not provided'}
Review text:
${review_text}`

  return {
    system: SYSTEM_PROMPT,
    messages: [{ role: 'user' as const, content: userMessage }],
  }
}
