import { NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'

export const runtime = 'nodejs'

export async function POST() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  const ctx = await getBusinessContext(supabase)
  if (!ctx || ctx.role !== 'owner') {
    return NextResponse.json({ error: 'forbidden' }, { status: 403 })
  }

  const serviceClient = createServiceClient()
  const { error } = await serviceClient
    .from('businesses')
    .update({
      gbp_refresh_token: null,
      gbp_account_name: null,
      gbp_location_name: null,
      gbp_connected_at: null,
      gbp_latitude: null,
      gbp_longitude: null,
      gbp_place_id: null,
      gbp_maps_uri: null,
      gbp_new_review_uri: null,
    })
    .eq('id', ctx.businessId)

  if (error) {
    console.error('GBP disconnect: failed to clear connection:', error)
    return NextResponse.json({ error: 'disconnect_failed' }, { status: 500 })
  }

  return NextResponse.json({ success: true })
}
