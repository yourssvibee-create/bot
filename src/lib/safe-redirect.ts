/**
 * Validates a `redirectTo` query param to prevent open-redirect attacks.
 *
 * Returns the input string if safe, otherwise null.
 * Callers should fall back to a hardcoded default when null is returned.
 *
 * Safe = relative path starting with a single '/', no protocol smuggling.
 */
export function isSafeRedirect(input: string | null | undefined): string | null {
  if (!input || typeof input !== 'string') return null
  if (input.length === 0 || input.length > 512) return null
  // Must start with a single forward slash
  if (!input.startsWith('/')) return null
  // Reject protocol-relative URLs (//evil.com)
  if (input.startsWith('//')) return null
  // Reject backslash-based URL smuggling (some browsers normalize \ to /)
  if (input.includes('\\')) return null
  // Reject embedded protocols (belt + suspenders)
  if (input.includes('://')) return null
  // Reject control chars / newlines that could break Location header
  if (/[\r\n\t\0]/.test(input)) return null
  return input
}
