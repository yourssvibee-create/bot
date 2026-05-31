import { NextRequest, NextResponse } from 'next/server'
import levenshtein from 'fast-levenshtein'
import { createClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'

export async function POST(request: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  const ctx = await getBusinessContext(supabase)
  if (!ctx) {
    return NextResponse.json({ error: 'no_business' }, { status: 403 })
  }

  let ai_response_id: string, posted_text: string
  try {
    const body = await request.json()
    ai_response_id = body.ai_response_id
    posted_text = body.posted_text
    if (!ai_response_id || typeof posted_text !== 'string') {
      return NextResponse.json({ error: 'Missing required fields' }, { status: 400 })
    }
  } catch {
    return NextResponse.json({ error: 'Invalid request body' }, { status: 400 })
  }

  const { data: row, error: fetchError } = await supabase
    .from('ai_responses')
    .select('id, business_id, review_id, draft_text, status')
    .eq('id', ai_response_id)
    .single()

  if (fetchError || !row) {
    return NextResponse.json({ error: 'Response not found' }, { status: 404 })
  }

  // Ownership check: row must belong to the user's business
  if (row.business_id !== ctx.businessId) {
    return NextResponse.json({ error: 'Forbidden' }, { status: 403 })
  }

  if (row.status === 'posted') {
    return NextResponse.json({ already_posted: true }, { status: 200 })
  }

  const trimmedDraft = (row.draft_text as string).trim()
  const trimmedPosted = posted_text.trim()
  const userEdited = trimmedPosted !== trimmedDraft
  const editDistance = userEdited ? levenshtein.get(trimmedDraft, trimmedPosted) : null

  const { error: updateError } = await supabase
    .from('ai_responses')
    .update({
      status: 'posted',
      posted_text: trimmedPosted,
      posted_at: new Date().toISOString(),
      user_edited: userEdited,
      edit_distance: editDistance,
    })
    .eq('id', ai_response_id)

  if (updateError) {
    console.error('Failed to update ai_response:', updateError)
    return NextResponse.json({ error: 'Failed to update response' }, { status: 500 })
  }

  // Best-effort: update the reviews table so UI filters work. Non-fatal if it fails.
  if (row.review_id) {
    const { error: reviewUpdateError } = await supabase
      .from('reviews')
      .update({ is_replied: true })
      .eq('id', row.review_id)
    if (reviewUpdateError) {
      console.error('Failed to update review replied status:', reviewUpdateError)
    }
  }

  return NextResponse.json({ success: true, user_edited: userEdited, edit_distance: editDistance })
}
