import { createClient } from '@/lib/supabase/server'
import { getBusinessContext } from '@/lib/business'
import { generateQRCodePNGBuffer } from '@/lib/qr'

export const runtime = 'nodejs'

export async function GET() {
  const supabase = await createClient()

  // 1. Auth guard
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) {
    return Response.json({ error: 'Unauthorized' }, { status: 401 })
  }

  // 2. Get business context
  const businessContext = await getBusinessContext(supabase)
  if (!businessContext) {
    return Response.json({ error: 'Business not found' }, { status: 404 })
  }

  // 3. Check subscription tier
  const { data: business } = await supabase
    .from('businesses')
    .select('subscription_tier')
    .eq('id', businessContext.businessId)
    .single()

  if (business?.subscription_tier !== 'gigachad') {
    return Response.json({ error: 'QR codes are a GigaChad feature' }, { status: 403 })
  }

  // 4. Generate QR code pointing to the review redirect URL
  const url = `https://ominvo.com/r/${businessContext.businessId}`
  const buffer = await generateQRCodePNGBuffer(url)

  return new Response(new Uint8Array(buffer), {
    headers: {
      'Content-Type': 'image/png',
      'Content-Disposition': 'attachment; filename="ominvo-qr.png"',
    },
  })
}
