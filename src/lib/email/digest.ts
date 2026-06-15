export function buildDigestEmail(params: {
  businessName: string
  userEmail: string
  period: 'daily' | 'weekly'
  reviews: Array<{ reviewer_name: string; rating: number; review_text: string | null; created_at: string }>
}): { subject: string; html: string } {
  const { businessName, period, reviews } = params

  const subject = `Your ${period} review digest — ${businessName}`

  function esc(s: string): string {
    return s
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
  }

  function stars(rating: number): string {
    return '&#9733;'.repeat(Math.max(0, Math.min(5, Math.round(rating))))
  }

  function snippet(text: string | null): string {
    if (!text) return '&mdash;'
    const trimmed = text.trim()
    const short = trimmed.length > 120 ? trimmed.slice(0, 120) + '…' : trimmed
    return esc(short)
  }

  function fmtDate(isoString: string): string {
    return new Date(isoString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      timeZone: 'UTC',
    })
  }

  const reviewRows = reviews
    .map(
      (r) => `
        <tr>
          <td style="padding:14px 16px;border-bottom:1px solid #eeeeee;vertical-align:top;">
            <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
              <tr>
                <td>
                  <span style="color:#D4A843;font-size:14px;letter-spacing:1px;">${stars(r.rating)}</span>
                  <span style="font-family:'Helvetica Neue',Arial,sans-serif;font-size:13px;font-weight:600;color:#111111;margin-left:8px;">${esc(r.reviewer_name)}</span>
                </td>
                <td align="right">
                  <span style="font-family:'Helvetica Neue',Arial,sans-serif;font-size:11px;color:#aaaaaa;">${fmtDate(r.created_at)}</span>
                </td>
              </tr>
              <tr>
                <td colspan="2" style="padding-top:6px;">
                  <p style="margin:0;font-family:'Helvetica Neue',Arial,sans-serif;font-size:13px;color:#555555;line-height:1.5;">${snippet(r.review_text)}</p>
                </td>
              </tr>
            </table>
          </td>
        </tr>`
    )
    .join('')

  const periodLabel = period === 'daily' ? 'Daily' : 'Weekly'
  const countLabel = reviews.length === 1 ? '1 new review' : `${reviews.length} new reviews`

  const html = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1.0">
  <title>${esc(subject)}</title>
</head>
<body style="margin:0;padding:0;background-color:#f0f0f0;font-family:'Helvetica Neue',Arial,sans-serif;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f0f0f0;padding:40px 20px;">
    <tr>
      <td align="center">
        <table role="presentation" width="600" cellspacing="0" cellpadding="0" border="0" style="max-width:600px;width:100%;background-color:#ffffff;">

          <!-- HEADER -->
          <tr>
            <td style="background-color:#0a0a0a;padding:20px 32px;border-radius:12px 12px 0 0;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>
                  <td>
                    <span style="font-family:Georgia,serif;font-size:20px;color:#ffffff;letter-spacing:2px;font-weight:normal;">OMINVO</span><span style="display:inline-block;width:5px;height:5px;background-color:#F5B84B;border-radius:50%;margin-left:3px;vertical-align:top;margin-top:6px;"></span>
                  </td>
                  <td align="right">
                    <span style="font-size:11px;color:#F5B84B;letter-spacing:1.5px;text-transform:uppercase;font-weight:600;font-family:'Helvetica Neue',Arial,sans-serif;">${periodLabel} Digest</span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- BODY -->
          <tr>
            <td style="padding:28px 32px 20px;">
              <p style="margin:0 0 6px 0;font-size:16px;color:#111111;font-weight:700;font-family:'Helvetica Neue',Arial,sans-serif;">${esc(businessName)}</p>
              <p style="margin:0 0 20px 0;font-size:13px;color:#888888;font-family:'Helvetica Neue',Arial,sans-serif;">${countLabel} in your ${period} window</p>
            </td>
          </tr>

          <!-- REVIEWS TABLE -->
          <tr>
            <td style="padding:0 32px 28px;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="border:1px solid #eeeeee;border-radius:10px;overflow:hidden;">
                ${reviewRows}
              </table>
            </td>
          </tr>

          <!-- CTA -->
          <tr>
            <td style="padding:0 32px 32px;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>
                  <td align="center">
                    <a href="https://ominvo.com/dashboard" style="display:inline-block;background-color:#F5B84B;color:#111111;font-size:14px;font-weight:700;text-decoration:none;padding:12px 24px;border-radius:100px;font-family:'Helvetica Neue',Arial,sans-serif;">View dashboard</a>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- FOOTER -->
          <tr>
            <td style="padding:16px 32px 28px;border-top:1px solid #eeeeee;border-radius:0 0 12px 12px;">
              <p style="margin:0;font-size:11px;color:#aaaaaa;line-height:1.7;font-family:'Helvetica Neue',Arial,sans-serif;">
                Manage notification preferences at <a href="https://ominvo.com/settings" style="color:#aaaaaa;">ominvo.com/settings</a>
              </p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>`

  return { subject, html }
}
