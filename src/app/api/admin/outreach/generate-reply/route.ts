import { NextRequest, NextResponse } from 'next/server'
import Anthropic from '@anthropic-ai/sdk'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { buildOutreachReplyPrompt } from '@/lib/prompts/coldOutreachReply'
import { buildOutreachEmail } from '@/lib/outreach/emailTemplate'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'
const anthropic = new Anthropic({ apiKey: process.env.ANTHROPIC_API_KEY })

export async function POST(request: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()

  if (!user || user.email !== ADMIN_EMAIL) {
    return NextResponse.json({ error: 'forbidden' }, { status: 403 })
  }

  try {
    const body = await request.json()
    const {
      business_name,
      google_maps_url,
      star_rating,
      reviewer_name,
      review_text,
    } = body

    if (typeof business_name !== 'string' || !business_name.trim()) {
      return NextResponse.json({ error: 'business_name is required' }, { status: 400 })
    }
    if (typeof review_text !== 'string' || !review_text.trim()) {
      return NextResponse.json({ error: 'review_text is required' }, { status: 400 })
    }
    if (typeof star_rating !== 'number' || !Number.isInteger(star_rating) || star_rating < 1 || star_rating > 5) {
      return NextResponse.json({ error: 'star_rating must be an integer between 1 and 5' }, { status: 400 })
    }

    const prompt = buildOutreachReplyPrompt({
      business_name: business_name.trim(),
      star_rating,
      review_text: review_text.trim(),
      reviewer_name: typeof reviewer_name === 'string' ? reviewer_name.trim() : null,
    })

    const message = await anthropic.messages.create({
      model: 'claude-haiku-4-5-20251001',
      max_tokens: 500,
      system: prompt.system,
      messages: prompt.messages,
    })

    const drafted_reply = message.content[0].type === 'text' ? message.content[0].text : ''

    const { subject: email_subject, body: email_body } = buildOutreachEmail({
      business_name: business_name.trim(),
      star_rating,
      drafted_reply,
    })

    const serviceClient = createServiceClient()
    const { data: insertedRow, error: insertError } = await serviceClient
      .from('outreach_generations')
      .insert({
        business_name: business_name.trim(),
        google_maps_url: typeof google_maps_url === 'string' && google_maps_url.trim() ? google_maps_url.trim() : null,
        star_rating,
        reviewer_name: typeof reviewer_name === 'string' && reviewer_name.trim() ? reviewer_name.trim() : null,
        review_text: review_text.trim(),
        drafted_reply,
        email_subject,
        email_body,
        admin_email: user.email,
      })
      .select('id')
      .single()

    if (insertError || !insertedRow) {
      console.error('Failed to insert outreach_generations row:', insertError)
      return NextResponse.json({ error: 'generation_failed' }, { status: 500 })
    }

    return NextResponse.json({ drafted_reply, email_subject, email_body, id: insertedRow.id })
  } catch (err) {
    console.error('Outreach generate-reply error:', err)
    return NextResponse.json({ error: 'generation_failed' }, { status: 500 })
  }
}
