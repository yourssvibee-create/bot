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
  let body: { memberId?: unknown }
  try {
    body = await req.json()
  } catch {
    return Response.json({ error: 'Invalid request body' }, { status: 400 })
  }

  const rawMemberId = body.memberId
  if (typeof rawMemberId !== 'string' || !rawMemberId.trim()) {
    return Response.json({ error: 'memberId is required' }, { status: 400 })
  }

  const serviceClient = createServiceClient()

  // 2. Look up the membership row
  const { data: memberRow, error: lookupError } = await serviceClient
    .from('business_members')
    .select('id, business_id, role')
    .eq('id', rawMemberId.trim())
    .single()

  if (lookupError || !memberRow) {
    return Response.json({ error: 'Member not found' }, { status: 404 })
  }

  // 3. Confirm the row belongs to the owner's business
  if ((memberRow.business_id as string) !== businessId) {
    return Response.json({ error: 'Member not found' }, { status: 404 })
  }

  // 4. Prevent removing the owner
  if ((memberRow.role as string) === 'owner') {
    return Response.json({ error: 'Cannot remove owner' }, { status: 400 })
  }

  // 5. Delete
  const { error: deleteError } = await serviceClient
    .from('business_members')
    .delete()
    .eq('id', rawMemberId.trim())

  if (deleteError) {
    console.error('Failed to remove business_member:', deleteError)
    return Response.json({ error: 'Failed to remove member' }, { status: 500 })
  }

  return Response.json({ ok: true })
}
