'use client'

import { Fragment, useState } from 'react'
import { Loader2, Check, XCircle, Copy } from 'lucide-react'

type GenerateResult = {
  drafted_reply: string
  email_subject: string
  email_body: string
  id: string
}

type HistoryRow = {
  id: string
  created_at: string
  business_name: string
  star_rating: number
  review_text: string
  email_subject: string
  email_body: string
  sent_at: string | null
}

function CopyButton({ text, label }: { text: string; label: string }) {
  const [copied, setCopied] = useState(false)
  return (
    <button
      type="button"
      onClick={() => {
        navigator.clipboard.writeText(text)
        setCopied(true)
        setTimeout(() => setCopied(false), 2000)
      }}
      className="flex items-center gap-1.5 px-3 py-1.5 text-xs bg-white/10 hover:bg-white/20 rounded-lg transition-colors cursor-pointer"
    >
      {copied ? <Check size={12} className="text-green-400" /> : <Copy size={12} />}
      {copied ? 'Copied' : label}
    </button>
  )
}

export default function OutreachTab() {
  const [businessName, setBusinessName] = useState('')
  const [googleMapsUrl, setGoogleMapsUrl] = useState('')
  const [starRating, setStarRating] = useState<number>(5)
  const [reviewerName, setReviewerName] = useState('')
  const [reviewText, setReviewText] = useState('')

  const [generating, setGenerating] = useState(false)
  const [genError, setGenError] = useState<string | null>(null)
  const [result, setResult] = useState<GenerateResult | null>(null)

  const [history, setHistory] = useState<HistoryRow[] | null>(null)
  const [historyLoading, setHistoryLoading] = useState(false)
  const [historyError, setHistoryError] = useState<string | null>(null)
  const [expandedId, setExpandedId] = useState<string | null>(null)
  const [markSentState, setMarkSentState] = useState<Map<string, 'saving' | 'saved' | 'error'>>(new Map())

  function resetForm() {
    setBusinessName('')
    setGoogleMapsUrl('')
    setStarRating(5)
    setReviewerName('')
    setReviewText('')
    setResult(null)
    setGenError(null)
  }

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    setGenError(null)

    if (!businessName.trim() || !reviewText.trim() || reviewText.trim().length < 20) {
      setGenError('Business name and a review of at least 20 characters are required.')
      return
    }

    setGenerating(true)
    try {
      const res = await fetch('/api/admin/outreach/generate-reply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          business_name: businessName.trim(),
          google_maps_url: googleMapsUrl.trim() || undefined,
          star_rating: starRating,
          reviewer_name: reviewerName.trim() || undefined,
          review_text: reviewText.trim(),
        }),
      })
      const data = await res.json()
      if (!res.ok) {
        setGenError(data.error === 'forbidden' ? 'Not authorized.' : 'Generation failed. Try again.')
        return
      }
      setResult(data)
      setHistory(null) // force refresh next time history is loaded
    } catch {
      setGenError('Generation failed. Try again.')
    } finally {
      setGenerating(false)
    }
  }

  async function loadHistory() {
    setHistoryLoading(true)
    setHistoryError(null)
    try {
      const res = await fetch('/api/admin/outreach/history')
      if (!res.ok) throw new Error(`Failed: ${res.status}`)
      const data = await res.json()
      setHistory(data.generations)
    } catch (e) {
      setHistoryError(e instanceof Error ? e.message : 'Failed to load history')
    } finally {
      setHistoryLoading(false)
    }
  }

  async function handleMarkSent(id: string) {
    setMarkSentState((m) => new Map(m).set(id, 'saving'))
    try {
      const res = await fetch('/api/admin/outreach/mark-sent', {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id }),
      })
      if (!res.ok) throw new Error()
      setHistory((prev) => prev ? prev.map((r) => r.id === id ? { ...r, sent_at: new Date().toISOString() } : r) : prev)
      setMarkSentState((m) => new Map(m).set(id, 'saved'))
    } catch {
      setMarkSentState((m) => new Map(m).set(id, 'error'))
    }
  }

  return (
    <div>
      <div className="bg-white/5 border border-white/10 rounded-2xl p-6 mb-8">
        <h3 className="text-white font-semibold mb-1">Generate outreach email</h3>
        <p className="text-sm text-gray-500 mb-5">
          Drafts an AI reply for an unanswered review, then wraps it into a cold email. Copy-only — nothing is sent or posted automatically.
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs text-gray-400 mb-1.5">Business name *</label>
              <input
                type="text"
                required
                value={businessName}
                onChange={(e) => setBusinessName(e.target.value)}
                className="w-full bg-[#161616] border border-white/15 rounded-lg px-3 py-2 text-sm text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
              />
            </div>
            <div>
              <label className="block text-xs text-gray-400 mb-1.5">Google Maps URL</label>
              <input
                type="url"
                value={googleMapsUrl}
                onChange={(e) => setGoogleMapsUrl(e.target.value)}
                className="w-full bg-[#161616] border border-white/15 rounded-lg px-3 py-2 text-sm text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">Star rating *</label>
            <div className="flex gap-2">
              {[1, 2, 3, 4, 5].map((n) => (
                <label
                  key={n}
                  className={`flex items-center justify-center w-10 h-10 rounded-lg border text-sm cursor-pointer transition-colors ${
                    starRating === n
                      ? 'bg-[#F5B84B] text-black border-[#F5B84B] font-semibold'
                      : 'bg-[#161616] border-white/15 text-gray-300 hover:border-white/30'
                  }`}
                >
                  <input
                    type="radio"
                    name="star_rating"
                    value={n}
                    checked={starRating === n}
                    onChange={() => setStarRating(n)}
                    className="sr-only"
                  />
                  {n}
                </label>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">Reviewer name</label>
            <input
              type="text"
              value={reviewerName}
              onChange={(e) => setReviewerName(e.target.value)}
              className="w-full bg-[#161616] border border-white/15 rounded-lg px-3 py-2 text-sm text-white focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
            />
          </div>

          <div>
            <label className="block text-xs text-gray-400 mb-1.5">Review text * (min 20 characters)</label>
            <textarea
              required
              minLength={20}
              rows={4}
              value={reviewText}
              onChange={(e) => setReviewText(e.target.value)}
              className="w-full bg-[#161616] border border-white/15 rounded-lg px-3 py-2 text-sm text-white resize-none focus:border-[#F5B84B]/60 focus:outline-none transition-colors"
            />
          </div>

          {genError && <p className="text-red-400 text-sm">{genError}</p>}

          <div className="flex items-center gap-3">
            <button
              type="submit"
              disabled={generating}
              className="px-4 py-2 text-sm bg-[#F5B84B] text-black font-medium rounded-lg hover:bg-[#F5B84B]/90 transition-colors cursor-pointer disabled:opacity-50 flex items-center gap-2"
            >
              {generating && <Loader2 size={14} className="animate-spin" />}
              {generating ? 'Generating…' : 'Generate reply'}
            </button>
            {result && (
              <button
                type="button"
                onClick={resetForm}
                className="px-4 py-2 text-sm border border-white/15 text-gray-300 rounded-lg hover:bg-white/5 transition-colors cursor-pointer"
              >
                New generation
              </button>
            )}
          </div>
        </form>
      </div>

      {result && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
          <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
            <div className="flex items-center justify-between mb-3">
              <p className="text-xs uppercase tracking-wide text-gray-400">Drafted reply</p>
              <CopyButton text={result.drafted_reply} label="Copy reply" />
            </div>
            <pre className="whitespace-pre-wrap font-mono text-sm text-gray-200 leading-relaxed">{result.drafted_reply}</pre>
          </div>

          <div className="bg-white/5 border border-white/10 rounded-2xl p-5">
            <div className="flex items-center justify-between mb-3">
              <p className="text-xs uppercase tracking-wide text-gray-400">Outreach email</p>
              <div className="flex gap-2">
                <CopyButton text={result.email_subject} label="Copy subject" />
                <CopyButton text={result.email_body} label="Copy email body" />
              </div>
            </div>
            <p className="text-sm text-gray-400 mb-2">
              <span className="text-gray-500">Subject: </span>{result.email_subject}
            </p>
            <pre className="whitespace-pre-wrap font-mono text-sm text-gray-200 leading-relaxed">{result.email_body}</pre>
          </div>
        </div>
      )}

      <div className="bg-white/5 border border-white/10 rounded-2xl overflow-hidden">
        <div className="px-4 py-3 bg-white/[0.07] flex items-center justify-between">
          <p className="text-xs text-gray-400 uppercase tracking-wide">Recent generations</p>
          <button
            onClick={loadHistory}
            disabled={historyLoading}
            className="text-xs text-gray-500 hover:text-gray-300 transition-colors cursor-pointer disabled:opacity-50"
          >
            {history === null ? 'Load' : 'Refresh'}
          </button>
        </div>

        {historyLoading && (
          <div className="flex items-center justify-center py-8">
            <Loader2 size={18} className="text-gray-400 animate-spin" />
          </div>
        )}
        {!historyLoading && historyError && (
          <div className="px-4 py-4 flex items-center gap-2 text-sm text-red-400">
            <XCircle size={14} />
            <span>{historyError}</span>
          </div>
        )}
        {!historyLoading && !historyError && history !== null && history.length === 0 && (
          <p className="px-4 py-8 text-center text-sm text-gray-500">No generations yet.</p>
        )}
        {!historyLoading && !historyError && history !== null && history.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px]">
              <thead>
                <tr className="border-b border-white/5">
                  <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Created</th>
                  <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Business</th>
                  <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Rating</th>
                  <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Review</th>
                  <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Sent</th>
                  <th className="text-left text-xs text-gray-500 uppercase tracking-wide px-4 py-2">Actions</th>
                </tr>
              </thead>
              <tbody>
                {history.map((row, i) => {
                  const isLast = i === history.length - 1
                  const isExpanded = expandedId === row.id
                  const sentState = markSentState.get(row.id)
                  return (
                    <Fragment key={row.id}>
                      <tr className={`hover:bg-white/[0.03] transition-colors ${isLast && !isExpanded ? '' : 'border-b border-white/5'}`}>
                        <td className="px-4 py-2 text-xs text-gray-500 whitespace-nowrap">
                          {new Date(row.created_at).toISOString().slice(0, 10)}
                        </td>
                        <td className="px-4 py-2 text-sm text-white">{row.business_name}</td>
                        <td className="px-4 py-2 text-xs text-[#F5B84B]">{row.star_rating}★</td>
                        <td className="px-4 py-2 text-xs text-gray-400 max-w-xs truncate">
                          {row.review_text.slice(0, 60)}{row.review_text.length > 60 ? '…' : ''}
                        </td>
                        <td className="px-4 py-2 text-xs">
                          {row.sent_at ? (
                            <span className="text-green-400">Sent</span>
                          ) : (
                            <span className="text-gray-600">—</span>
                          )}
                        </td>
                        <td className="px-4 py-2">
                          <div className="flex items-center gap-3">
                            <button
                              onClick={() => setExpandedId(isExpanded ? null : row.id)}
                              className="text-xs text-[#F5B84B] hover:text-[#F5B84B]/80 cursor-pointer"
                            >
                              {isExpanded ? 'Hide' : 'View'}
                            </button>
                            {!row.sent_at && (
                              <button
                                onClick={() => handleMarkSent(row.id)}
                                disabled={sentState === 'saving'}
                                className="text-xs text-gray-400 hover:text-white cursor-pointer disabled:opacity-50"
                              >
                                {sentState === 'saving' ? 'Saving…' : 'Mark sent'}
                              </button>
                            )}
                            {sentState === 'error' && <XCircle size={12} className="text-red-400" />}
                          </div>
                        </td>
                      </tr>
                      {isExpanded && (
                        <tr className={isLast ? '' : 'border-b border-white/5'}>
                          <td colSpan={6} className="px-4 py-4 bg-white/[0.02]">
                            <p className="text-xs text-gray-500 mb-1">Subject: {row.email_subject}</p>
                            <pre className="whitespace-pre-wrap font-mono text-xs text-gray-300 leading-relaxed">{row.email_body}</pre>
                          </td>
                        </tr>
                      )}
                    </Fragment>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
