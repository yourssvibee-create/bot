import { NextRequest, NextResponse } from 'next/server'
import { createClient, createServiceClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'

export const runtime = 'nodejs'

export async function DELETE(
  req: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })

  const ctx = await getBusinessContext(supabase)
  if (!ctx || ctx.role !== 'owner') {
    return NextResponse.json({ error: 'forbidden' }, { status: 403 })
  }

  const serviceClient = createServiceClient()

  const { data: business, error: businessError } = await serviceClient
    .from('businesses')
    .select('subscription_tier')
    .eq('id', ctx.businessId)
    .single()

  if (businessError || !business) {
    return NextResponse.json({ error: 'not_found' }, { status: 404 })
  }

  if (business.subscription_tier !== 'gigachad') {
    return NextResponse.json({ error: 'gigachad_required' }, { status: 403 })
  }

  const { id } = await params

  const { data: deleted, error: deleteError } = await serviceClient
    .from('competitors')
    .delete()
    .eq('id', id)
    .eq('business_id', ctx.businessId)
    .select('id')

  if (deleteError) {
    console.error('competitors DELETE: delete failed:', deleteError)
    return NextResponse.json({ error: 'delete_failed' }, { status: 500 })
  }

  if (!deleted || deleted.length === 0) {
    return NextResponse.json({ error: 'not_found' }, { status: 404 })
  }

  return NextResponse.json({ success: true })
}
