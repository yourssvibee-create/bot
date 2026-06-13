import { createClient, createServiceClient } from '@/lib/supabase/server'

export async function POST(req: Request) {
  // 1. Require authentication
  const supabase = await createClient()
  const {
    data: { user },
    error: authError,
  } = await supabase.auth.getUser()

  if (authError || !user) {
    return Response.json({ error: 'Unauthorized' }, { status: 401 })
  }

  // Parse body
  let body: { token?: unknown }
  try {
    body = await req.json()
  } catch {
    return Response.json({ error: 'Invalid request body' }, { status: 400 })
  }

  const rawToken = body.token
  if (typeof rawToken !== 'string' || !rawToken.trim()) {
    return Response.json({ error: 'token is required' }, { status: 400 })
  }

  const serviceClient = createServiceClient()

  // 2. Look up invite by token
  const { data: invite, error: inviteError } = await serviceClient
    .from('team_invites')
    .select('*')
    .eq('token', rawToken.trim())
    .single()

  if (inviteError || !invite) {
    return Response.json({ error: 'Invite not found or invalid' }, { status: 404 })
  }

  // 3. Check invite status
  if (invite.status !== 'pending') {
    return Response.json({ error: 'Invite already used or revoked' }, { status: 400 })
  }

  // 4. Check expiry — mark expired if past
  if (new Date(invite.expires_at as string) < new Date()) {
    await serviceClient
      .from('team_invites')
      .update({ status: 'expired' })
      .eq('id', invite.id)
    return Response.json({ error: 'Invite expired' }, { status: 400 })
  }

  // 5. Validate email match (case-insensitive)
  if ((invite.email as string).toLowerCase() !== user.email?.toLowerCase()) {
    return Response.json(
      { error: 'This invite is for a different email address' },
      { status: 403 }
    )
  }

  // 6. Check user is not already a member of any business
  const { data: existingMembership } = await serviceClient
    .from('business_members')
    .select('id')
    .eq('user_id', user.id)
    .maybeSingle()

  if (existingMembership) {
    return Response.json({ error: 'You already belong to a business' }, { status: 400 })
  }

  // 7. Re-check seat cap on the invite's business
  const { count: seatCount } = await serviceClient
    .from('business_members')
    .select('id', { count: 'exact', head: true })
    .eq('business_id', invite.business_id)

  if ((seatCount ?? 0) >= 3) {
    return Response.json({ error: 'Team is full' }, { status: 400 })
  }

  // 8. Insert member row
  const { error: memberError } = await serviceClient
    .from('business_members')
    .insert({
      business_id: invite.business_id,
      user_id: user.id,
      role: 'member',
      invited_by: invite.invited_by,
    })

  if (memberError) {
    console.error('Failed to insert business_member:', memberError)
    return Response.json({ error: 'Failed to accept invite' }, { status: 500 })
  }

  // 9. Mark invite accepted — rollback member insert if this fails
  const { error: updateError } = await serviceClient
    .from('team_invites')
    .update({ status: 'accepted' })
    .eq('id', invite.id)

  if (updateError) {
    console.error('Failed to update invite status, rolling back member insert:', updateError)
    await serviceClient
      .from('business_members')
      .delete()
      .eq('business_id', invite.business_id)
      .eq('user_id', user.id)
    return Response.json({ error: 'Failed to accept invite' }, { status: 500 })
  }

  return Response.json({ ok: true, businessId: invite.business_id })
}
