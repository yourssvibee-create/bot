export const REFERRAL_CODE_RE = /^[0-9A-F]{8}$/i

export function normalizeReferralCode(input: string | null | undefined): string | null {
  if (!input) return null
  const trimmed = input.trim().toUpperCase()
  return REFERRAL_CODE_RE.test(trimmed) ? trimmed : null
}

export function discountPercentForReferrals(count: number): number {
  if (!count || count < 1) return 0
  return Math.min(4 + count, 10)
}

export function buildShareUrl(code: string): string {
  return `https://ominvo.com/signup?ref=${code}`
}
