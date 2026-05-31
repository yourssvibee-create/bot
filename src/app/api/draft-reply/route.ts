import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'
import { createClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'

const anthropic = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY })
const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i

export async function POST(request: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  const ctx = await getBusinessContext(supabase)
  if (!ctx) {
    return NextResponse.json({ error: 'no_business' }, { status: 403 })
  }

  // Paywall check — read tier from businesses table
  const { data: businessRow, error: businessRowError } = await supabase
    .from('businesses')
    .select('subscription_tier')
    .eq('id', ctx.businessId)
    .single()

  if (businessRowError || !businessRow) {
    return NextResponse.json({ error: 'business_not_found' }, { status: 500 })
  }

  if (businessRow.subscription_tier === 'noob') {
    const now = new Date()
    const monthStart = new Date(now.getFullYear(), now.getMonth(), 1).toISOString()

    const { count, error: countError } = await supabase
      .from('ai_responses')
      .select('id', { count: 'exact', head: true })
      .eq('business_id', ctx.businessId)
      .gte('created_at', monthStart)

    if (countError) {
      console.error('Failed to count AI responses:', countError)
      return NextResponse.json({ error: 'server_error' }, { status: 500 })
    }

    if ((count ?? 0) >= 5) {
      return NextResponse.json(
        { error: 'limit_reached', limit: 5, used: count },
        { status: 403 }
      )
    }
  }

  try {
    const { reviewText, rating, reviewerName, reviewId, tone } = await request.json()
    if (!reviewText || !rating || !reviewerName) {
      return NextResponse.json({ error: 'Missing required fields' }, { status: 400 })
    }
    const validTones = ['professional', 'friendly', 'apologetic', 'concise']
    const selectedTone: string = validTones.includes(tone) ? tone : 'professional'

    const toneInstructions: Record<string, string> = {
      professional: `Tone: professional and composed.
Rules:
- No exclamation marks ever
- Do not start with "Thank you"
- No phrases like "thank you for sharing" or "we appreciate your feedback"
- 2-3 sentences only
- Sound like a real business owner, not a corporate template
- Measured, credible, direct`,

      friendly: `Tone: warm and genuinely casual — like a real person, not a business.
Rules:
- Sound like a human being, not a company
- Short punchy sentences
- Use contractions naturally (we're, I'd, you'll)
- Never use corporate phrases like "we strive to provide" or "your experience is important to us"
- Do not start with "Thank you"
- 2-3 sentences MAX
- Must feel completely different from a formal reply`,

      apologetic: `Tone: deeply sorry and human.
Rules:
- Lead with the apology — not "thank you for your feedback"
- Name the specific problem they mentioned, show you actually read it
- Make the reviewer feel genuinely heard, not handled
- Do NOT rush to solutions until you have shown real remorse
- No corporate language whatsoever
- 2-3 sentences
- Sound like a real person who feels bad, not a PR statement`,

      concise: `Tone: brief and direct.
HARD RULES:
- EXACTLY 2 sentences. Not 3. Not 1. TWO.
- Sentence 1: acknowledge the specific issue they mentioned
- Sentence 2: invite them to reach out directly — do NOT invent phone numbers, credits, discounts, or any specific offers
- Zero filler words
- Zero pleasantries
- Do not start with "Thank you"
- No exclamation marks
- No placeholder text like [phone number] or [email]
- Every word must earn its place`,
    }
    const toneInstruction = toneInstructions[selectedTone]
    const message = await anthropic.messages.create({
      model: 'claude-haiku-4-5-20251001',
      max_tokens: 300,
      messages: [{
        role: 'user',
        content: `You are a real business owner — not a PR team, not a chatbot — replying to a customer review on Google. You write like a human. You never use corporate filler.

${toneInstruction}

For negative reviews (1-2 stars): acknowledge their specific complaint, show you read it, invite them to reach out.
For positive reviews (4-5 stars): thank them genuinely and invite them back.
For neutral (3 stars): acknowledge what went right and what you will fix.

FORBIDDEN PHRASES — never use any of these:
- "thank you for sharing"
- "we strive to provide"
- "your experience is important to us"
- "we appreciate your feedback"
- "we take this seriously"
- "please don't hesitate"
- "we apologize for any inconvenience"

Write only the reply text. No quotes. No preamble. No sign-off.

Reviewer first name: ${reviewerName.split(' ')[0]}
Rating: ${rating}/5
Review: ${reviewText}`,
      }],
    })

    const reply = message.content[0].type === 'text' ? message.content[0].text : ''

    const { data: insertedRow, error: insertError } = await supabase
      .from('ai_responses')
      .insert({
        user_id: user.id,
        business_id: ctx.businessId,
        review_id: typeof reviewId === 'string' && UUID_RE.test(reviewId) ? reviewId : null,
        draft_text: reply,
        status: 'draft',
        tokens_used: message.usage.input_tokens + message.usage.output_tokens,
      })
      .select('id')
      .single()

    if (insertError || !insertedRow) {
      console.error('Failed to insert ai_response:', insertError)
      return NextResponse.json({ error: 'Failed to save draft' }, { status: 500 })
    }

    return NextResponse.json({ reply, id: insertedRow.id })
  } catch (error) {
    console.error('Draft reply error:', error)
    return NextResponse.json({ error: 'Failed to generate reply' }, { status: 500 })
  }
}
