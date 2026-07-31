const SEARCH_URL = 'https://places.googleapis.com/v1/places:searchText'
const DETAILS_URL = 'https://places.googleapis.com/v1/places'
const CACHE_TTL_MS = 6 * 60 * 60 * 1000

// Field masks control the billing SKU for Places API (New) — do not add
// fields beyond what's used here without checking the cost impact first.
const SEARCH_FIELD_MASK = 'places.id,places.displayName,places.formattedAddress'
const DETAILS_FIELD_MASK = 'id,displayName,rating,userRatingCount'

export type PlaceSearchResult = {
  placeId: string
  name: string
  address: string
}

export type PlaceDetailsResult = {
  placeId: string
  name: string | null
  rating: number | null
  reviewCount: number | null
}

type GoogleSearchTextResponse = {
  places?: Array<{
    id?: string
    displayName?: { text?: string; languageCode?: string }
    formattedAddress?: string
  }>
}

type GooglePlaceDetailsResponse = {
  id?: string
  displayName?: { text?: string; languageCode?: string }
  rating?: number
  userRatingCount?: number
}

const detailsCache = new Map<string, { data: PlaceDetailsResult; expiresAt: number }>()

function getApiKey(): string {
  const key = process.env.GOOGLE_PLACES_API_KEY
  if (!key) {
    throw new Error('GOOGLE_PLACES_API_KEY is not set')
  }
  return key
}

export async function searchPlaces(
  query: string,
  lat: number,
  lng: number
): Promise<PlaceSearchResult[]> {
  if (typeof query !== 'string' || query.trim().length === 0) {
    throw new Error('searchPlaces: query must be a non-empty string')
  }
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
    throw new Error('searchPlaces: lat and lng must be finite numbers')
  }

  const apiKey = getApiKey()

  const res = await fetch(SEARCH_URL, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Goog-Api-Key': apiKey,
      'X-Goog-FieldMask': SEARCH_FIELD_MASK,
    },
    body: JSON.stringify({
      textQuery: query,
      maxResultCount: 5,
      locationBias: {
        circle: {
          center: { latitude: lat, longitude: lng },
          radius: 20000,
        },
      },
    }),
  })

  if (!res.ok) {
    const body = await res.text()
    throw new Error(`searchPlaces: Google Places request failed (${res.status}): ${body}`)
  }

  const data = (await res.json()) as GoogleSearchTextResponse
  const places = data.places ?? []

  return places
    .filter((p) => typeof p.id === 'string' && p.id.length > 0)
    .map((p) => ({
      placeId: p.id as string,
      name: p.displayName?.text ?? '',
      address: p.formattedAddress ?? '',
    }))
}

export async function getPlaceDetails(placeIds: string[]): Promise<PlaceDetailsResult[]> {
  if (!Array.isArray(placeIds)) {
    throw new Error('getPlaceDetails: placeIds must be an array')
  }
  if (placeIds.length === 0) {
    return []
  }

  const apiKey = getApiKey()
  const now = Date.now()

  return Promise.all(
    placeIds.map(async (placeId): Promise<PlaceDetailsResult> => {
      const cached = detailsCache.get(placeId)
      if (cached && cached.expiresAt > now) {
        return cached.data
      }

      try {
        const res = await fetch(`${DETAILS_URL}/${encodeURIComponent(placeId)}`, {
          headers: {
            'X-Goog-Api-Key': apiKey,
            'X-Goog-FieldMask': DETAILS_FIELD_MASK,
          },
        })

        if (!res.ok) {
          return { placeId, name: null, rating: null, reviewCount: null }
        }

        const data = (await res.json()) as GooglePlaceDetailsResponse
        const result: PlaceDetailsResult = {
          placeId,
          name: data.displayName?.text ?? null,
          rating: typeof data.rating === 'number' ? data.rating : null,
          reviewCount: typeof data.userRatingCount === 'number' ? data.userRatingCount : null,
        }

        detailsCache.set(placeId, { data: result, expiresAt: now + CACHE_TTL_MS })
        return result
      } catch {
        return { placeId, name: null, rating: null, reviewCount: null }
      }
    })
  )
}
