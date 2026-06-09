// Pure server components — no 'use client', no JS, no state

// ─── HELPERS ─────────────────────────────────────────────────────────────────

function ptc(cx: number, cy: number, r: number, angle: number) {
  return { x: cx + r * Math.cos(angle), y: cy + r * Math.sin(angle) }
}

function slicePath(cx: number, cy: number, r: number, start: number, end: number): string {
  const s = ptc(cx, cy, r, start)
  const e = ptc(cx, cy, r, end)
  const large = end - start > Math.PI ? 1 : 0
  return `M ${cx} ${cy} L ${s.x.toFixed(2)} ${s.y.toFixed(2)} A ${r} ${r} 0 ${large} 1 ${e.x.toFixed(2)} ${e.y.toFixed(2)} Z`
}

// ─── COMPONENT 1: PriceCompareBar ─────────────────────────────────────────────

type PriceCompareBarProps = {
  items: { label: string; value: number; max: number; color?: string }[]
}

export function PriceCompareBar({ items }: PriceCompareBarProps) {
  return (
    <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 my-6">
      <div className="space-y-4">
        {items.map(({ label, value, max, color = '#F5B84B' }) => {
          const pct = Math.min(100, Math.max(0, (value / max) * 100))
          return (
            <div key={label} className="flex items-center gap-4">
              <span className="w-32 text-sm text-gray-400 flex-shrink-0">{label}</span>
              <div className="flex-1 h-3 bg-white/10 rounded-full overflow-hidden">
                <div
                  className="h-full rounded-full"
                  style={{ width: `${pct}%`, backgroundColor: color }}
                />
              </div>
              <span className="text-sm font-semibold text-white w-12 text-right flex-shrink-0">
                {value}
              </span>
            </div>
          )
        })}
      </div>
    </div>
  )
}

// ─── COMPONENT 2: PieChart ────────────────────────────────────────────────────

type PieChartProps = {
  slices: { label: string; value: number; color: string }[]
  title?: string
}

export function PieChart({ slices, title }: PieChartProps) {
  const total = slices.reduce((s, sl) => s + sl.value, 0)
  let cumAngle = -Math.PI / 2
  const computed = slices.map(sl => {
    const sweep = total > 0 ? (sl.value / total) * 2 * Math.PI : 0
    const d = slicePath(100, 100, 80, cumAngle, cumAngle + sweep)
    cumAngle += sweep
    return { label: sl.label, color: sl.color, value: sl.value, d }
  })

  return (
    <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 text-center my-6">
      {title && (
        <p className="text-xs uppercase tracking-[0.16em] text-gray-500 mb-4">{title}</p>
      )}
      <svg viewBox="0 0 200 200" className="w-48 h-48 mx-auto">
        {computed.map(({ label, color, d }) => (
          <path key={label} d={d} fill={color} />
        ))}
        <circle cx={100} cy={100} r={48} fill="#161616" />
        <text x={100} y={104} textAnchor="middle" fill="white" fontSize={14} fontFamily="serif">
          {total}
        </text>
      </svg>
      <div className="flex flex-wrap justify-center gap-x-5 gap-y-2 mt-4">
        {computed.map(({ label, color, value }) => (
          <div key={label} className="flex items-center gap-1.5">
            <span
              className="w-2.5 h-2.5 rounded-full flex-shrink-0"
              style={{ backgroundColor: color }}
            />
            <span className="text-xs text-gray-400">
              {label} ({total > 0 ? Math.round((value / total) * 100) : 0}%)
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

// ─── COMPONENT 3: LineChart ───────────────────────────────────────────────────

type LineChartProps = {
  points: { label: string; value: number }[]
  title?: string
  color?: string
}

export function LineChart({ points, title, color = '#F5B84B' }: LineChartProps) {
  const PL = 40, PR = 20, PT = 30, PB = 35
  const W = 400, H = 200
  const chartW = W - PL - PR
  const chartH = H - PT - PB

  const maxVal = points.length > 0 ? Math.max(...points.map(p => p.value)) : 1
  const n = points.length

  function toX(i: number) {
    return n > 1 ? PL + (i / (n - 1)) * chartW : PL + chartW / 2
  }
  function toY(v: number) {
    return PT + (1 - v / (maxVal || 1)) * chartH
  }

  const polyPts = points
    .map((p, i) => `${toX(i).toFixed(1)},${toY(p.value).toFixed(1)}`)
    .join(' ')
  const gridSteps = [0, 0.25, 0.5, 0.75, 1]

  return (
    <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 my-6">
      {title && (
        <p className="text-[10px] uppercase tracking-[0.16em] text-gray-500 mb-3">{title}</p>
      )}
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full">
        {gridSteps.map((f, gi) => {
          const v = maxVal * f
          const y = toY(v)
          return (
            <g key={gi}>
              <line
                x1={PL} y1={y} x2={W - PR} y2={y}
                stroke="rgba(255,255,255,0.1)"
                strokeWidth={1}
              />
              <text x={PL - 5} y={y + 4} textAnchor="end" fill="#6b7280" fontSize={10}>
                {Math.round(v)}
              </text>
            </g>
          )
        })}
        <polyline
          points={polyPts}
          fill="none"
          stroke={color}
          strokeWidth={2.5}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        {points.map((p, i) => {
          const x = toX(i)
          const y = toY(p.value)
          return (
            <g key={p.label}>
              <circle cx={x} cy={y} r={4} fill={color} />
              <text x={x} y={y - 8} textAnchor="middle" fill="white" fontSize={10}>
                {p.value}
              </text>
            </g>
          )
        })}
        {points.map((p, i) => (
          <text
            key={`xl-${i}`}
            x={toX(i)}
            y={H - 5}
            textAnchor="middle"
            fill="#6b7280"
            fontSize={10}
          >
            {p.label}
          </text>
        ))}
      </svg>
    </div>
  )
}

// ─── COMPONENT 4: CompareTable ────────────────────────────────────────────────

type CompareTableProps = {
  headers: string[]
  rows: { label: string; values: (string | boolean)[] }[]
  highlightCol?: number
}

export function CompareTable({ headers, rows, highlightCol }: CompareTableProps) {
  return (
    <div className="bg-[#111111] border border-white/[0.08] rounded-2xl overflow-hidden w-full my-6">
      <table className="w-full text-sm">
        <thead>
          <tr className="bg-[#1a1a1a]">
            <th className="px-4 py-3 text-left text-xs uppercase tracking-wider text-gray-400 font-medium">
              Feature
            </th>
            {headers.map((h, i) => (
              <th
                key={h}
                className={`px-4 py-3 text-left text-xs uppercase tracking-wider font-medium ${
                  i === highlightCol ? 'text-[#F5B84B] font-semibold' : 'text-gray-400'
                }`}
              >
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, ri) => (
            <tr
              key={row.label}
              className={`border-b border-white/[0.06] ${ri % 2 === 1 ? 'bg-white/[0.02]' : ''}`}
            >
              <td className="px-4 py-3 text-sm text-gray-300">{row.label}</td>
              {row.values.map((val, ci) => {
                const isHighlight = ci === highlightCol
                if (typeof val === 'boolean') {
                  return (
                    <td key={ci} className="px-4 py-3">
                      {val
                        ? <span className="text-[#F5B84B] font-bold">✓</span>
                        : <span className="text-gray-600">—</span>
                      }
                    </td>
                  )
                }
                return (
                  <td
                    key={ci}
                    className={`px-4 py-3 text-sm ${isHighlight ? 'text-white' : 'text-gray-300'}`}
                  >
                    {val}
                  </td>
                )
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

// ─── COMPONENT 5: StatCallout ─────────────────────────────────────────────────

type StatCalloutProps = {
  stats: { value: string; label: string; sub?: string }[]
}

export function StatCallout({ stats }: StatCalloutProps) {
  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-4 my-6">
      {stats.map(({ value, label, sub }) => (
        <div
          key={label}
          className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6 flex-1"
        >
          <p className="text-3xl font-serif text-white">{value}</p>
          <p className="text-sm text-gray-400 mt-1">{label}</p>
          {sub && <p className="text-xs text-gray-600 mt-1">{sub}</p>}
        </div>
      ))}
    </div>
  )
}
