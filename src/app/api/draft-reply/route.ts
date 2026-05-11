import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'
import { createClient } from '@/lib/supabase/server'

const anthropic = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY })

export async function POST(request: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  try {
    const { reviewText, rating, reviewerName } = await request.json()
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
    return NextResponse.json({ reply })
  } catch (error) {
    console.error('Draft reply error:', error)
    return NextResponse.json({ error: 'Failed to generate reply' }, { status: 500 })
  }
}
