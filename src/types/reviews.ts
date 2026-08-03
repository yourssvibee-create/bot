export interface Review {
  id: string          // real rows are uuid
  name: string        // maps from reviews.reviewer_name
  rating: number
  text: string         // maps from reviews.review_text (may be empty)
  createdAt: Date      // maps from reviews.review_date, converted to Date at the query boundary
  replied: boolean     // maps from reviews.is_replied
}
