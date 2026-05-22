'use client';

import { useState } from 'react';

export default function RoiCalculator() {
  const [raw, setRaw] = useState('25,000');

  const numericValue = parseInt(raw.replace(/,/g, ''), 10) || 0;
  const annualImpact = Math.round(numericValue * 0.07 * 12);

  function handleChange(e: React.ChangeEvent<HTMLInputElement>) {
    const digits = e.target.value.replace(/[^0-9]/g, '');
    setRaw(digits ? parseInt(digits, 10).toLocaleString('en-US') : '');
  }

  return (
    <div className="bg-white/5 border border-white/10 rounded-2xl p-8 max-w-xl mx-auto">
      <label className="block text-gray-400 text-sm mb-2" htmlFor="monthly-revenue">
        Your monthly revenue
      </label>
      <div className="flex items-center border border-white/20 rounded-xl px-4 py-3 bg-white/5 focus-within:border-white/40 transition-colors">
        <span className="text-gray-400 mr-2 select-none">$</span>
        <input
          id="monthly-revenue"
          type="text"
          inputMode="numeric"
          value={raw}
          onChange={handleChange}
          className="bg-transparent text-white text-lg w-full outline-none"
          placeholder="25,000"
        />
      </div>
      <p className="font-serif text-4xl font-bold mt-8 text-[#F5B84B]">
        Estimated annual impact: ${annualImpact.toLocaleString('en-US')}
      </p>
      <p className="text-gray-500 text-sm mt-4 leading-relaxed">
        Based on research: a 1-star rating increase drives 5–9% more revenue. Businesses using active reply management typically see a 0.2★ improvement within 90 days.
      </p>
      <p className="text-white font-semibold text-lg mt-6">
        Ominvo costs $30 a month.
      </p>
    </div>
  );
}
