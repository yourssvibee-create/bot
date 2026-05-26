import { createClient } from '@/lib/supabase/server'
import { createClient as createServiceClient } from '@supabase/supabase-js'
import { redirect } from 'next/navigation'
import AdminClient from './AdminClient'

const ADMIN_EMAIL = 'nishantaduttaa@gmail.com'

export default async function AdminPage() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()

  if (!user || user.email !== ADMIN_EMAIL) {
    redirect('/dashboard')
  }

  const supabaseAdmin = createServiceClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.SUPABASE_SERVICE_ROLE_KEY!,
    { auth: { autoRefreshToken: false, persistSession: false } }
  )

  const { data: users, error } = await supabaseAdmin
    .from('users')
    .select('id, email, business_name, business_type, subscription_tier, subscription_status, created_at, stripe_customer_id')
    .order('created_at', { ascending: false })

  const { data: tierHistory } = await supabaseAdmin
    .from('tier_history')
    .select('id, user_id, from_tier, to_tier, changed_by, created_at')
    .order('created_at', { ascending: false })
    .limit(100)

  return (
    <div className="min-h-screen bg-[#0A0A0A] text-white">
      <div className="max-w-7xl mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="font-serif text-3xl text-white">Admin</h1>
          <p className="font-sans text-sm text-gray-500 mt-1">Internal — not visible to customers</p>
        </div>

        {error ? (
          <p className="text-red-400 text-sm">Failed to load users: {error.message}</p>
        ) : (
          <AdminClient users={users ?? []} tierHistory={tierHistory ?? []} />
        )}
      </div>
    </div>
  )
}
