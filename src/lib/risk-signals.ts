import { createServiceClient } from '@/lib/supabase/server'

type SignalType =
  | 'chargeback'
  | 'spam_testimonial'
  | 'failed_payment'
  | 'manual_flag'
  | 'tos_violation'

type Severity = 'low' | 'medium' | 'high'

export async function insertRiskSignal(args: {
  businessId: string
  signalType: SignalType
  severity: Severity
  payload?: Record<string, unknown>
}): Promise<{ error: string | null }> {
  const db = createServiceClient()
  const { error } = await db.from('risk_signals').insert({
    business_id: args.businessId,
    signal_type: args.signalType,
    severity: args.severity,
    payload: args.payload ?? {},
  })
  if (error) {
    console.error('[risk-signals] insert failed:', error.message)
    return { error: error.message }
  }
  return { error: null }
}
