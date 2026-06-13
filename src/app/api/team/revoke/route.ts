import { requireBusinessOwner } from '@/lib/auth/owner-check'
import { createServiceClient } from '@/lib/supabase/server'

export async function POST(req: Request) {
  // 1. Authorize
  const ownerCheck = await requireBusinessOwner()
  if (ownerCheck.error) {
    return Response.json(
      { error: ownerCheck.error.message },
      { status: ownerCheck.error.status }
    )
  }
  const { businessId } = ownerCheck

  // Parse body
  let body: { inviteId?: unknown }
  try {
    body = await req.json()
  } catch {
    return Response.json({ error: 'Invalid request body' }, { status: 400 })
  }

  const rawInviteId = body.inviteId
  if (typeof rawInviteId !== 'string' || !rawInviteId.trim()) {
    return Response.json({ error: 'inviteId is required' }, { status: 400 })
  }

  const serviceClient = createServiceClient()

  // 2. Update status — scoped to this business and pending only
  const { data: updated, error } = await serviceClient
    .from('team_invites')
    .update({ status: 'revoked' })
    .eq('id', rawInviteId.trim())
    .eq('business_id', businessId)
    .eq('status', 'pending')
    .select('id')

  if (error) {
    console.error('team_invites revoke error:', error)
    return Response.json({ error: 'Failed to revoke invite' }, { status: 500 })
  }

  // 3. If nothing was updated, invite wasn't found or was already used
  if (!updated || updated.length === 0) {
    return Response.json({ error: 'Invite not found or already used' }, { status: 404 })
  }

  return Response.json({ ok: true })
}
