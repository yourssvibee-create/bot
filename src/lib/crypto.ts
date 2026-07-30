/**
 * AES-256-GCM helpers for encrypting OAuth refresh tokens at rest
 * (e.g. gbp_refresh_token on the businesses table).
 * Rotating GBP_TOKEN_KEY invalidates every token encrypted with the old key.
 */
import { randomBytes, createCipheriv, createDecipheriv } from 'node:crypto'

function getKey(): Buffer {
  const key = process.env.GBP_TOKEN_KEY
  if (!key || key.length !== 64) {
    throw new Error('GBP_TOKEN_KEY missing or malformed')
  }
  return Buffer.from(key, 'hex')
}

export function encryptToken(plaintext: string): string {
  const key = getKey()
  const iv = randomBytes(12)
  const cipher = createCipheriv('aes-256-gcm', key, iv)
  const ciphertext = Buffer.concat([cipher.update(plaintext, 'utf8'), cipher.final()])
  const authTag = cipher.getAuthTag()
  return `${iv.toString('base64')}.${authTag.toString('base64')}.${ciphertext.toString('base64')}`
}

export function decryptToken(payload: string): string {
  const parts = payload.split('.')
  if (parts.length !== 3) {
    throw new Error('Invalid token payload')
  }
  const key = getKey()
  const [ivB64, authTagB64, ciphertextB64] = parts
  const iv = Buffer.from(ivB64, 'base64')
  const authTag = Buffer.from(authTagB64, 'base64')
  const ciphertext = Buffer.from(ciphertextB64, 'base64')
  const decipher = createDecipheriv('aes-256-gcm', key, iv)
  decipher.setAuthTag(authTag)
  const plaintext = Buffer.concat([decipher.update(ciphertext), decipher.final()])
  return plaintext.toString('utf8')
}
