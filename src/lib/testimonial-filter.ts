import { RegExpMatcher, englishDataset, englishRecommendedTransformers } from 'obscenity'

const profanityMatcher = new RegExpMatcher({
  ...englishDataset.build(),
  ...englishRecommendedTransformers,
})

const URL_PATTERN = /https?:\/\/|www\.|\.com\b|\.net\b|\.org\b|\.io\b/i
const REPEATED_CHAR_PATTERN = /(.)\1{5,}/
const MIN_LENGTH = 15
const CAPS_RATIO_THRESHOLD = 0.7
const CAPS_MIN_LETTERS = 10

export function filterTestimonial(text: string): { flagged: boolean; reason?: string } {
  if (text.length < MIN_LENGTH) {
    return { flagged: true, reason: 'Text too short' }
  }

  if (profanityMatcher.hasMatch(text)) {
    return { flagged: true, reason: 'Contains profanity' }
  }

  if (URL_PATTERN.test(text)) {
    return { flagged: true, reason: 'Contains URL or link' }
  }

  if (REPEATED_CHAR_PATTERN.test(text)) {
    return { flagged: true, reason: 'Excessive repeated characters' }
  }

  const letters = text.replace(/[^a-zA-Z]/g, '')
  if (letters.length >= CAPS_MIN_LETTERS) {
    const upperCount = (letters.match(/[A-Z]/g) ?? []).length
    if (upperCount / letters.length > CAPS_RATIO_THRESHOLD) {
      return { flagged: true, reason: 'Excessive caps' }
    }
  }

  return { flagged: false }
}
