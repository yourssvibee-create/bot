import { NextRequest, NextResponse } from 'next/server'
import { createServiceClient, createClient } from '@/lib/supabase/server'
import { Resend } from 'resend'
import { insertRiskSignal } from '@/lib/risk-signals'
import { appealApprovedEmail } from '@/lib/email/templates/appeal-approved'
import { appealDeniedEmail } from '@/lib/email/templates/appeal-denied'

const FOUNDER_EMAIL = 'nishantaduttaa@gmail.com'

async function getOwnerEmail(db: ReturnType<typeof createServiceClient>, businessId: string): Promise<string | null> {
  try {
    const { data: memberRow } = await db
      .from('business_members')
      .select('user_id')
      .eq('business_id', businessId)
      .eq('role', 'owner')
      .limit(1)
      .maybeSingle()
    if (!memberRow) return null
    const { data: ownerData } = await db.auth.admin.getUserById(memberRow.user_id)
    return ownerData?.user?.email ?? null
  } catch {
    return null
  }
}

export async function POST(req: NextRequest) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user || user.email !== FOUNDER_EMAIL) {
    return NextResponse.json({ error: 'unauthorized' }, { status: 403 })
  }

  const body = await req.json().catch(() => null)
  if (
    !body ||
    typeof body.appeal_id !== 'string' ||
    (body.action !== 'approve' && body.action !== 'deny')
  ) {
    return NextResponse.json({ error: 'invalid payload' }, { status: 400 })
  }

  const { appeal_id, action, note } = body as {
    appeal_id: string
    action: 'approve' | 'deny'
    note?: string
  }

  const db = createServiceClient()

  // Fetch appeal
  const { data: appeal } = await db
    .from('appeals')
    .select('id, blocked_business_id, status')
    .eq('id', appeal_id)
    .maybeSingle()

  if (!appeal) {
    return NextResponse.json({ error: 'appeal not found' }, { status: 404 })
  }
  if (appeal.status !== 'pending') {
    return NextResponse.json({ error: 'appeal already decided' }, { status: 409 })
  }

  // Fetch block row to get business_id and tier snapshot
  const { data: blockRow } = await db
    .from('blocked_businesses')
    .select('id, business_id, tier_at_block')
    .eq('id', appeal.blocked_business_id)
    .maybeSingle()

  if (!blockRow) {
    return NextResponse.json({ error: 'block record not found' }, { status: 404 })
  }

  const businessId = blockRow.business_id

  // Fetch business name
  const { data: biz } = await db
    .from('businesses')
    .select('id, name')
    .eq('id', businessId)
    .maybeSingle()

  const businessName = biz?.name ?? '(unknown)'
  const resend = new Resend(process.env.RESEND_API_KEY)

  if (action === 'approve') {
    const now = new Date().toISOString()
    const restoredTier = (blockRow as unknown as { tier_at_block: string | null }).tier_at_block ?? 'noob'

    // Soft-delete block row — preserve for audit trail
    await db
      .from('blocked_businesses')
      .update({ lifted_at: now, lifted_reason: 'appeal_approved', lifted_by: user.id })
      .eq('id', appeal.blocked_business_id)

    // Restore business — reinstate tier as goodwill, set status active
    await db
      .from('businesses')
      .update({ risk_level: 'green', subscription_status: 'active', subscription_tier: restoredTier })
      .eq('id', businessId)

    // Mark appeal approved
    await db
      .from('appeals')
      .update({
        status: 'approved',
        decided_at: now,
        decided_by: user.id,
        decision_note: note ?? null,
      })
      .eq('id', appeal_id)

    // Audit signal
    await insertRiskSignal({
      businessId,
      signalType: 'manual_flag',
      severity: 'low',
      payload: { action: 'appeal_approved', by: user.email, appeal_id, note: note ?? null },
    })

    // Send approval email
    const ownerEmail = await getOwnerEmail(db, businessId)
    if (ownerEmail) {
      const { subject, html, text } = appealApprovedEmail({ businessName, tierName: restoredTier, decisionNote: note })
      const { error: emailErr } = await resend.emails.send({
        from: 'Ominvo Notices <notices@ominvo.com>',
        to: ownerEmail,
        replyTo: 'support@ominvo.com',
        subject, html, text,
      })
      if (emailErr) console.error('[appeal-decide] approval email failed:', emailErr)
    } else {
      console.error('[appeal-decide] owner email lookup failed for approval, business_id:', businessId)
    }
  } else {
    // Deny — keep block row, just update appeal
    await db
      .from('appeals')
      .update({
        status: 'denied',
        decided_at: new Date().toISOString(),
        decided_by: user.id,
        decision_note: note ?? null,
      })
      .eq('id', appeal_id)

    // Audit signal
    await insertRiskSignal({
      businessId,
      signalType: 'manual_flag',
      severity: 'low',
      payload: { action: 'appeal_denied', by: user.email, appeal_id, note: note ?? null },
    })

    // Send denial email
    const ownerEmail = await getOwnerEmail(db, businessId)
    if (ownerEmail) {
      const { subject, html, text } = appealDeniedEmail({ businessName, decisionNote: note })
      const { error: emailErr } = await resend.emails.send({
        from: 'Ominvo Notices <notices@ominvo.com>',
        to: ownerEmail,
        replyTo: 'support@ominvo.com',
        subject, html, text,
      })
      if (emailErr) console.error('[appeal-decide] denial email failed:', emailErr)
    } else {
      console.error('[appeal-decide] owner email lookup failed for denial, business_id:', businessId)
    }
  }

  return NextResponse.json({ ok: true })
}
