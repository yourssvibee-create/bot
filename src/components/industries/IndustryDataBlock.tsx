'use client'

import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, LabelList,
} from 'recharts'
import { Bell, MessageSquare, TrendingUp, Star, AlertCircle } from 'lucide-react'
import type { IndustryData } from '@/components/industries/IndustryData'

const ICON_MAP: Record<string, React.ComponentType<{ size?: number; className?: string }>> = {
  Bell, MessageSquare, TrendingUp, Star, AlertCircle,
}

const CHART_GRID = <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
const CHART_TOOLTIP = {
  contentStyle: {
    backgroundColor: '#1a1a1a',
    border: '1px solid rgba(255,255,255,0.1)',
    borderRadius: '8px',
    color: '#fff',
  },
}
const X_AXIS_PROPS = { stroke: '#4b5563', tick: { fill: '#9ca3af', fontSize: 12 } } as const
const Y_AXIS_PROPS = { stroke: '#4b5563', tick: { fill: '#9ca3af', fontSize: 12 } } as const

const Divider = () => (
  <div className="w-full h-px bg-gradient-to-r from-transparent via-[#F5B84B]/40 to-transparent" />
)

export default function IndustryDataBlock({ data }: { data: IndustryData }) {
  return (
    <>
      {/* STAT CARDS */}
      <section className="bg-[#080808] py-20 px-4">
        <div className="max-w-6xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">The data</p>
          <h2 className="text-3xl font-serif text-white mb-3">The problem in numbers</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-10">
            {data.statCards.map((card, i) => (
              <div key={i} className="bg-[#161616] border border-white/[0.12] rounded-2xl p-7">
                <p className="text-5xl font-bold text-[#F5B84B]">{card.number}</p>
                <p className="text-base text-white font-medium mt-2">{card.label}</p>
                <p className="text-sm text-gray-400 mt-2 leading-relaxed">{card.context}</p>
                <p className="text-xs text-gray-600 mt-3 italic">{card.source}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <Divider />

      {/* BAR CHART 1 */}
      <section className="bg-[#0A0A0A] py-20 px-4">
        <div className="max-w-6xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">Trend</p>
          <h2 className="text-3xl font-serif text-white mb-1">{data.barChart1.title}</h2>
          <p className="text-gray-400 text-base mb-8">{data.barChart1.subtitle}</p>
          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.barChart1.data} margin={{ top: 20, right: 20, left: 0, bottom: 0 }}>
                  {CHART_GRID}
                  <XAxis dataKey={data.barChart1.xKey ?? 'year'} {...X_AXIS_PROPS} />
                  <YAxis domain={[0, 100]} {...Y_AXIS_PROPS} tickFormatter={(v) => v + '%'} />
                  <Tooltip {...CHART_TOOLTIP} formatter={(v: unknown) => [String(v) + '%', data.barChart1.title]} />
                  <Bar dataKey="value" fill="#F5B84B" radius={[4, 4, 0, 0]}>
                    <LabelList dataKey="value" position="top" fill="#9ca3af" fontSize={12} formatter={(v: unknown) => String(v) + '%'} />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            <p className="text-xs text-gray-600 mt-4">Source: {data.barChart1.source}</p>
          </div>
        </div>
      </section>

      <Divider />

      {/* BAR CHART 2 */}
      <section className="bg-[#080808] py-20 px-4">
        <div className="max-w-6xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">Rising bar</p>
          <h2 className="text-3xl font-serif text-white mb-1">{data.barChart2.title}</h2>
          <p className="text-gray-400 text-base mb-8">{data.barChart2.subtitle}</p>
          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.barChart2.data} margin={{ top: 20, right: 20, left: 0, bottom: 0 }}>
                  {CHART_GRID}
                  <XAxis dataKey={data.barChart2.xKey ?? 'year'} {...X_AXIS_PROPS} />
                  <YAxis domain={[0, 100]} {...Y_AXIS_PROPS} tickFormatter={(v) => v + '%'} />
                  <Tooltip {...CHART_TOOLTIP} formatter={(v: unknown) => [String(v) + '%', data.barChart2.title]} />
                  <Bar dataKey="value" fill="rgba(245,184,75,0.8)" radius={[4, 4, 0, 0]}>
                    <LabelList dataKey="value" position="top" fill="#9ca3af" fontSize={12} formatter={(v: unknown) => String(v) + '%'} />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
            <p className="text-xs text-gray-600 mt-4">Source: {data.barChart2.source}</p>
          </div>
        </div>
      </section>

      <Divider />

      {/* DONUT CHART */}
      <section className="bg-[#0A0A0A] py-20 px-4">
        <div className="max-w-6xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">The cost of silence</p>
          <h2 className="text-3xl font-serif text-white mb-1">{data.donut.title}</h2>
          <p className="text-gray-400 text-base mb-8">{data.donut.subtitle}</p>
          <div className="bg-[#161616] border border-white/[0.12] rounded-2xl p-6">
            <div className="flex flex-col md:flex-row items-center gap-8">
              <div className="flex-shrink-0">
                <PieChart width={300} height={300}>
                  <Pie
                    data={data.donut.data}
                    cx={150}
                    cy={150}
                    innerRadius={80}
                    outerRadius={130}
                    dataKey="value"
                    strokeWidth={0}
                  >
                    {data.donut.data.map((seg, i) => (
                      <Cell key={i} fill={seg.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    {...CHART_TOOLTIP}
                    formatter={(v: unknown) => [String(v) + '%']}
                  />
                </PieChart>
              </div>
              <div className="flex flex-col gap-4">
                {data.donut.data.map((seg, i) => (
                  <div key={i} className="flex items-center gap-3">
                    <span
                      className="w-3 h-3 rounded-full flex-shrink-0"
                      style={{ backgroundColor: seg.color }}
                    />
                    <span className="text-gray-300 text-sm flex-1">{seg.name}</span>
                    <span className="text-white font-bold text-sm">{seg.value}%</span>
                  </div>
                ))}
              </div>
            </div>
            <p className="text-xs text-gray-600 mt-4">Source: {data.donut.source}</p>
          </div>
        </div>
      </section>

      <Divider />

      {/* FIXES GRID */}
      <section className="bg-[#111111] py-20 px-4">
        <div className="max-w-6xl mx-auto">
          <p className="text-xs uppercase tracking-[0.15em] text-gray-500 mb-3">The fix</p>
          <h2 className="text-3xl font-serif text-white mb-10">
            How Ominvo fixes it for {data.name}
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {data.fixes.map((fix, i) => {
              const Icon = ICON_MAP[fix.icon] ?? Bell
              return (
                <div key={i} className="bg-[#161616] border border-white/[0.12] rounded-2xl p-7">
                  <Icon size={24} className="text-[#F5B84B]" />
                  <h3 className="text-lg font-semibold text-white mt-3">{fix.headline}</h3>
                  <p className="text-sm text-gray-400 mt-2 leading-relaxed">{fix.body}</p>
                </div>
              )
            })}
          </div>
        </div>
      </section>
    </>
  )
}
