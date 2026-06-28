export const BLOCK_REASON_TEMPLATES: { label: string; text: string }[] = [
  {
    label: 'Chargeback filed',
    text: 'A chargeback was filed against your most recent payment. Per Section 14 of our Terms of Service, filing a chargeback while continuing to use the service is grounds for immediate termination. Your subscription has been cancelled with no refund issued. If you believe this chargeback was filed in error, you can submit an appeal within 30 days using the link in this email.',
  },
  {
    label: 'Spam testimonials',
    text: 'Your account was flagged for repeated submission of testimonials that appear to be spam, fake, or copied from other sources. This violates Section 7 (Acceptable Use) of our Terms of Service, which prohibits submission of false or misleading content. Your account has been terminated and we will not issue a refund for the current billing period. You may appeal this decision within 30 days.',
  },
  {
    label: 'Failed payments',
    text: 'We attempted to recover payment on your subscription multiple times over the past 14 days and all attempts were declined. Per Section 4 (Payment Terms) and Section 14 of our Terms, your account is being terminated for non-payment. No refund applies — this termination is for unpaid services, not a service issue. If your payment method is now working, you can resubscribe at any time at ominvo.com/pricing.',
  },
  {
    label: 'Abusive communication',
    text: "We've received support communications from your account containing abusive, threatening, or harassing language directed at our team or other users. Per Section 7 (Acceptable Use) and Section 14, this violates our Terms of Service and your account has been terminated. No refund will be issued. We take staff safety seriously — appeals are reviewed but rarely granted in cases of clear abuse. You have 30 days to submit one.",
  },
  {
    label: 'Multi-account fraud',
    text: "We've detected that multiple Ominvo accounts have been created from the same source, payment method, or device pattern that overlaps with previously terminated accounts. This is grounds for termination under Section 7 and Section 14 of our Terms of Service. Your access has been revoked, all related accounts are blocked, and no refunds will be issued. If you believe this detection was in error, you may submit an appeal within 30 days.",
  },
  {
    label: 'TOS violation (other)',
    text: 'Your account has been terminated for repeated violation of our Terms of Service, specifically Section 7 (Acceptable Use). The specific violations are documented in our internal records and were reviewed before this decision. Per Section 14, this termination is for cause and no refund will be issued. You have 30 days to submit an appeal if you believe this was made in error.',
  },
  {
    label: 'Manual decision',
    text: 'This account has been terminated following a manual review by our team. The specific reasons are documented internally and were considered before this decision was made. Per Section 14 of our Terms, this termination is final unless overturned through the appeal process. No refund will be issued. You have 30 days from this notice to submit an appeal using the link below.',
  },
  {
    label: 'Rate limit abuse',
    text: 'Your account has been terminated for excessive automated traffic to our AI reply service. Our systems flagged unusually high request volumes from your network — beyond what any single small business legitimately needs. This violates Section 7 (Acceptable Use) of our Terms of Service. Per Section 14, this termination is for cause and no refund will be issued. If this was a mistake — for example, an office sharing one connection across multiple accounts — submit an appeal within 30 days using the link in your suspension email.',
  },
]
