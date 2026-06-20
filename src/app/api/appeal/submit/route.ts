import { NextRequest, NextResponse } from 'next/server'
import { createServiceClient } from '@/lib/supabase/server'
import { Resend } from 'resend'
import { appealReceivedEmail } from '@/lib/email/templates/appeal-received'

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null)
  if (!body || typeof body.token !== 'string' || typeof body.message !== 'string') {
    return NextResponse.json({ error: 'invalid payload' }, { status: 400 })
  }

  const { token, message } = body

  if (!UUID_RE.test(token)) {
    return NextResponse.json({ error: 'invalid token format' }, { status: 400 })
  }
  if (message.length < 50 || message.length > 2000) {
    return NextResponse.json({ error: 'message must be 50–2000 characters' }, { status: 400 })
  }

  const db = createServiceClient()

  const { data: blockRow } = await db
    .from('blocked_businesses')
    .select('id, business_id, blocked_at')
    .eq('id', token)
    .is('lifted_at', null)
    .maybeSingle()

  if (!blockRow) {
    return NextResponse.json({ error: 'appeal link not found' }, { status: 404 })
  }

  const expiryDate = new Date(blockRow.blocked_at)
  expiryDate.setDate(expiryDate.getDate() + 30)
  if (expiryDate < new Date()) {
    return NextResponse.json({ error: 'appeal window has expired' }, { status: 410 })
  }

  const { data: existingAppeal } = await db
    .from('appeals')
    .select('id')
    .eq('blocked_business_id', token)
    .maybeSingle()

  if (existingAppeal) {
    return NextResponse.json({ error: 'appeal already submitted' }, { status: 409 })
  }

  const { data: inserted, error: insertErr } = await db
    .from('appeals')
    .insert({
      blocked_business_id: token,
      token: crypto.randomUUID(),
      message,
      status: 'pending',
    })
    .select('id, submitted_at')
    .single()

  if (insertErr || !inserted) {
    return NextResponse.json({ error: insertErr?.message ?? 'insert failed' }, { status: 500 })
  }

  // Look up owner email for confirmation email
  try {
    const { data: memberRow } = await db
      .from('business_members')
      .select('user_id')
      .eq('business_id', blockRow.business_id)
      .eq('role', 'owner')
      .limit(1)
      .maybeSingle()

    if (memberRow) {
      const { data: ownerData } = await db.auth.admin.getUserById(memberRow.user_id)
      const ownerEmail = ownerData?.user?.email

      if (ownerEmail) {
        const { data: bizRow } = await db
          .from('businesses')
          .select('name')
          .eq('id', blockRow.business_id)
          .maybeSingle()

        const { subject, html, text } = appealReceivedEmail({
          businessName: bizRow?.name ?? '(unknown)',
          appealMessage: message,
          submittedAt: new Date(inserted.submitted_at).toLocaleDateString('en-US', {
            year: 'numeric', month: 'long', day: 'numeric',
          }),
        })

        const resend = new Resend(process.env.RESEND_API_KEY)
        const { error: emailErr } = await resend.emails.send({
          from: 'Ominvo Notices <notices@ominvo.com>',
          to: ownerEmail,
          replyTo: 'support@ominvo.com',
          subject,
          html,
          text,
        })
        if (emailErr) console.error('[appeal/submit] email send failed:', emailErr)
      }
    }
  } catch (e) {
    console.error('[appeal/submit] owner email lookup failed:', e)
  }

  return NextResponse.json({ ok: true })
}
