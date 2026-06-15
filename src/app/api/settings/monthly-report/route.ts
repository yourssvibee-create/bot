import { requireBusinessOwner } from '@/lib/auth/owner-check'
import { createServiceClient } from '@/lib/supabase/server'

export async function POST(req: Request) {
  const ownerCheck = await requireBusinessOwner()
  if (ownerCheck.error) {
    return Response.json(
      { error: ownerCheck.error.message },
      { status: ownerCheck.error.status }
    )
  }
  const { businessId } = ownerCheck

  let body: { enabled?: unknown }
  try {
    body = await req.json()
  } catch {
    return Response.json({ error: 'Invalid request body' }, { status: 400 })
  }

  if (typeof body.enabled !== 'boolean') {
    return Response.json({ error: 'enabled must be a boolean' }, { status: 400 })
  }

  const enabled = body.enabled

  const db = createServiceClient()
  const { error } = await db
    .from('businesses')
    .update({ email_monthly_report: enabled })
    .eq('id', businessId)

  if (error) {
    console.error('monthly-report toggle error:', error)
    return Response.json({ error: 'Failed to update setting' }, { status: 500 })
  }

  return Response.json({ ok: true, enabled })
}
