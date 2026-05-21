import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'
import { createClient } from '@/lib/supabase/server'

const anthropic = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY })
const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i

export async function POST(request: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  // Paywall check
  const { data: userRow, error: userRowError } = await supabase
    .from('users')
    .select('subscription_tier')
    .eq('id', user.id)
    .single()

  if (userRowError || !userRow) {
    return NextResponse.json({ error: 'user_not_found' }, { status: 500 })
  }

  if (userRow.subscription_tier === 'noob') {
    const now = new Date()
    const monthStart = new Date(now.getFullYear(), now.getMonth(), 1).toISOString()

    const { count, error: countError } = await supabase
      .from('ai_responses')
      .select('id', { count: 'exact', head: true })
      .eq('user_id', user.id)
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
    const { reviewText, rating, reviewerName, reviewId } = await request.json()
    if (!reviewText || !rating || !reviewerName) {
      return NextResponse.json({ error: 'Missing required fields' }, { status: 400 })
    }

    const message = await anthropic.messages.create({
      model: 'claude-haiku-4-5-20251001',
      max_tokens: 300,
      messages: [{
        role: 'user',
        content: `You are a professional business owner replying to a customer review on Google. Write a warm, genuine, professional reply. Keep it 2-4 sentences. Address the reviewer by first name only. For negative reviews (1-2 stars), acknowledge the concern sincerely and invite them to reach out directly. For positive reviews (4-5 stars), thank them warmly and invite them back. For neutral (3 stars), acknowledge both positives and commitment to improve. Write only the reply text, nothing else, no quotes around it.

Reviewer: ${reviewerName}
Rating: ${rating}/5
Review: ${reviewText}`,
      }],
    })

    const reply = message.content[0].type === 'text' ? message.content[0].text : ''

    const { data: insertedRow, error: insertError } = await supabase
      .from('ai_responses')
      .insert({
        user_id: user.id,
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
