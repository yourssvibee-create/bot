'use client'

import { useState } from 'react'
import { Loader2, Check, XCircle } from 'lucide-react'

type User = {
  id: string
  email: string
  business_name: string | null
  business_type: string | null
  subscription_tier: string
  subscription_status: string
  created_at: string
  stripe_customer_id: string | null
}

type RowState = 'idle' | 'saving' | 'saved' | 'error'

export default function AdminClient({ users: initialUsers }: { users: User[] }) {
  const [users, setUsers] = useState<User[]>(initialUsers)
  const [rowState, setRowState] = useState<Map<string, RowState>>(new Map())

  const total = users.length
  const noobCount = users.filter(u => u.subscription_tier === 'noob').length
  const chadCount = users.filter(u => u.subscription_tier === 'chad').length
  const gigachadCount = users.filter(u => u.subscription_tier === 'gigachad').length

  async function handleTierChange(userId: string, newTier: string, prevTier: string) {
    setUsers(prev => prev.map(u => u.id === userId ? { ...u, subscription_tier: newTier } : u))
    setRowState(prev => new Map(prev).set(userId, 'saving'))

    try {
      const res = await fetch('/api/admin/update-tier', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ userId, tier: newTier }),
      })

      if (!res.ok) {
        throw new Error(await res.text())
      }

      setRowState(prev => new Map(prev).set(userId, 'saved'))
      setTimeout(() => {
        setRowState(prev => new Map(prev).set(userId, 'idle'))
      }, 1500)
    } catch (err) {
      console.error('Failed to update tier:', err)
      setUsers(prev => prev.map(u => u.id === userId ? { ...u, subscription_tier: prevTier } : u))
      setRowState(prev => new Map(prev).set(userId, 'error'))
      setTimeout(() => {
        setRowState(prev => new Map(prev).set(userId, 'idle'))
      }, 2500)
    }
  }

  return (
    <div>
      {/* Stats strip */}
      <div className="grid grid-cols-4 gap-3 mb-6">
        {[
          { label: 'Total Users', value: total, gold: false },
          { label: 'Noob', value: noobCount, gold: false },
          { label: 'Chad', value: chadCount, gold: true },
          { label: 'GigaChad', value: gigachadCount, gold: true },
        ].map(({ label, value, gold }) => (
          <div key={label} className="bg-white/5 border border-white/10 rounded-2xl p-4">
            <p className="text-xs text-gray-500 uppercase tracking-wide mb-1">{label}</p>
            <p className={`text-2xl font-semibold ${gold ? 'text-[#F5B84B]' : 'text-white'}`}>{value}</p>
          </div>
        ))}
      </div>

      {/* Table */}
      {users.length === 0 ? (
        <p className="text-center text-gray-500 py-16">No users yet.</p>
      ) : (
        <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="bg-white/[0.07]">
                <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Email</th>
                <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Business</th>
                <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Type</th>
                <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Tier</th>
                <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Status</th>
                <th className="text-left text-xs text-gray-400 uppercase tracking-wide px-4 py-3">Signed Up</th>
              </tr>
            </thead>
            <tbody>
              {users.map((user, i) => {
                const state = rowState.get(user.id) ?? 'idle'
                const isLast = i === users.length - 1
                return (
                  <tr
                    key={user.id}
                    className={`hover:bg-white/[0.03] transition-colors ${isLast ? '' : 'border-b border-white/5'}`}
                  >
                    <td className="px-4 py-3">
                      <span className="font-mono text-sm truncate block max-w-[240px]">{user.email}</span>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-200">{user.business_name ?? '—'}</td>
                    <td className="px-4 py-3 text-xs text-gray-400 uppercase">{user.business_type ?? '—'}</td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        <select
                          value={user.subscription_tier}
                          disabled={state === 'saving'}
                          onChange={e => handleTierChange(user.id, e.target.value, user.subscription_tier)}
                          className="bg-[#161616] border border-white/15 rounded-lg px-3 py-1.5 text-sm text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors disabled:opacity-50"
                        >
                          <option value="noob">noob</option>
                          <option value="chad">chad</option>
                          <option value="gigachad">gigachad</option>
                        </select>
                        {state === 'saving' && <Loader2 size={14} className="text-gray-400 animate-spin" />}
                        {state === 'saved' && <Check size={14} className="text-green-400" />}
                        {state === 'error' && <XCircle size={14} className="text-red-400" />}
                      </div>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-400">{user.subscription_status}</td>
                    <td className="px-4 py-3 text-xs text-gray-500">
                      {new Date(user.created_at).toISOString().slice(0, 10)}
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
