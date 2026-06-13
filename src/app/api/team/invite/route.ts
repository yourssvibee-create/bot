import { Resend } from 'resend'
import { requireBusinessOwner } from '@/lib/auth/owner-check'
import { createServiceClient } from '@/lib/supabase/server'
import { inviteEmail } from '@/lib/email/templates/InviteEmail'

const resend = new Resend(process.env.RESEND_API_KEY)

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/

export async function POST(req: Request) {
  // 1. Authorize — must be an authenticated GigaChad owner
  const ownerCheck = await requireBusinessOwner()
  if (ownerCheck.error) {
    return Response.json(
      { error: ownerCheck.error.message },
      { status: ownerCheck.error.status }
    )
  }
  const { userId, businessId } = ownerCheck

  // 2. Parse body
  let body: { email?: unknown }
  try {
    body = await req.json()
  } catch {
    return Response.json({ error: 'Invalid request body' }, { status: 400 })
  }

  // 3. Validate email
  const rawEmail = body.email
  if (typeof rawEmail !== 'string' || !rawEmail.trim()) {
    return Response.json({ error: 'email is required' }, { status: 400 })
  }
  if (!EMAIL_RE.test(rawEmail.trim())) {
    return Response.json({ error: 'Invalid email format' }, { status: 400 })
  }

  // 4. Normalize
  const normalizedEmail = rawEmail.trim().toLowerCase()

  const serviceClient = createServiceClient()

  // 5. Reject self-invite — resolve owner email via admin API
  const adminOwnerResult = await serviceClient.auth.admin.getUserById(userId)
  const ownerUser = adminOwnerResult.data?.user ?? null
  if (!ownerUser) {
    return Response.json({ error: 'Failed to resolve owner account' }, { status: 500 })
  }
  if (ownerUser.email?.toLowerCase() === normalizedEmail) {
    return Response.json({ error: "You can't invite yourself" }, { status: 400 })
  }

  // 6. Seat cap: count active members for this business (max 3)
  const { count: memberCount, error: countError } = await serviceClient
    .from('business_members')
    .select('id', { count: 'exact', head: true })
    .eq('business_id', businessId)

  if (countError) {
    return Response.json({ error: 'Failed to check seat count' }, { status: 500 })
  }
  if ((memberCount ?? 0) >= 3) {
    return Response.json(
      { error: 'Team is full (3 seats max on GigaChad)' },
      { status: 400 }
    )
  }

  // 7. Check if email already belongs to a member of this business
  const { data: adminListData } = await serviceClient.auth.admin.listUsers()
  const existingUser = adminListData?.users?.find(
    (u) => u.email?.toLowerCase() === normalizedEmail
  )
  if (existingUser) {
    const { data: existingMember } = await serviceClient
      .from('business_members')
      .select('id')
      .eq('business_id', businessId)
      .eq('user_id', existingUser.id)
      .maybeSingle()
    if (existingMember) {
      return Response.json({ error: 'Already a team member' }, { status: 400 })
    }
  }

  // 8. Insert invite row — token, expires_at, role default in DB
  const { data: invite, error: insertError } = await serviceClient
    .from('team_invites')
    .insert({
      business_id: businessId,
      email: normalizedEmail,
      invited_by: userId,
      status: 'pending',
    })
    .select('id, token, expires_at')
    .single()

  if (insertError) {
    if (insertError.code === '23505') {
      return Response.json(
        { error: 'Invite already pending for this email' },
        { status: 400 }
      )
    }
    console.error('team_invites insert error:', insertError)
    return Response.json({ error: 'Failed to create invite' }, { status: 500 })
  }

  // 9. Build accept URL
  const appUrl = process.env.NEXT_PUBLIC_APP_URL || 'https://ominvo.com'
  const acceptUrl = `${appUrl}/accept-invite?token=${invite.token}`

  // 10. Fetch business name for email
  const { data: businessRow } = await serviceClient
    .from('businesses')
    .select('name')
    .eq('id', businessId)
    .single()
  const businessName = (businessRow?.name as string | null) ?? 'Your Business'

  // 11. Send invite email
  const { subject, html, text } = inviteEmail({
    businessName,
    inviterEmail: ownerUser.email ?? '',
    acceptUrl,
    expiresAt: new Date(invite.expires_at as string),
  })

  const { error: emailError } = await resend.emails.send({
    from: 'Ominvo Team <team@ominvo.com>',
    to: normalizedEmail,
    replyTo: 'support@ominvo.com',
    subject,
    html,
    text,
  })

  if (emailError) {
    // Invite row is created — email failure is non-fatal. Log and continue.
    console.error('Resend error on invite email:', emailError)
  }

  return Response.json({
    ok: true,
    inviteId: invite.id,
    email: normalizedEmail,
    expiresAt: invite.expires_at,
  })
}
