export function newReviewAlertEmail(params: {
  businessName: string
  reviewerName: string
  rating: number
  reviewText: string
  dashboardUrl: string
  unsubscribeUrl: string
}): { subject: string; html: string; text: string } {
  const { businessName, reviewerName, rating, reviewText, dashboardUrl, unsubscribeUrl } = params
  const stars = '★'.repeat(rating) + '☆'.repeat(5 - rating)
  const subject = `New ${rating}-star review from ${reviewerName}`

  function esc(s: string): string {
    return s
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
  }

  const html = `<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(subject)}</title>
</head>
<body style="margin:0;padding:0;background-color:#0A0A0A;font-family:'Helvetica Neue',Arial,sans-serif;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#0A0A0A;padding:40px 20px;">
    <tr>
      <td align="center">
        <table role="presentation" width="560" cellspacing="0" cellpadding="0" border="0" style="max-width:560px;width:100%;">

          <!-- Logo -->
          <tr>
            <td style="padding:0 0 32px 0;">
              <span style="font-family:Georgia,serif;font-size:28px;color:#FFFFFF;letter-spacing:-1px;">ominvo</span><span style="display:inline-block;width:8px;height:8px;background:#F5B84B;border-radius:50%;margin-left:4px;vertical-align:top;margin-top:4px;"></span>
            </td>
          </tr>

          <!-- Card -->
          <tr>
            <td style="background-color:#141414;border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:32px;">

              <p style="margin:0 0 8px 0;color:#888888;font-size:12px;letter-spacing:1px;text-transform:uppercase;">New review · ${esc(businessName)}</p>

              <div style="background-color:rgba(255,255,255,0.04);border-radius:12px;padding:20px;margin:20px 0 24px 0;">
                <p style="margin:0 0 4px 0;color:#FFFFFF;font-size:16px;font-weight:600;">${esc(reviewerName)}</p>
                <p style="margin:0 0 12px 0;color:#F5B84B;font-size:18px;letter-spacing:2px;">${stars}</p>
                <p style="margin:0;color:#cccccc;font-size:14px;line-height:1.6;">${esc(reviewText)}</p>
              </div>

              <a href="${dashboardUrl}" style="display:inline-block;background-color:#FFFFFF;color:#0A0A0A;text-decoration:none;font-size:14px;font-weight:600;padding:12px 24px;border-radius:999px;">View and reply</a>

              <p style="margin:24px 0 0 0;color:#666666;font-size:12px;line-height:1.6;font-style:italic;">Reviews answered within 4 hours are 3x more likely to be updated by the customer.</p>

            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="padding:32px 0 0 0;text-align:center;">
              <p style="margin:0;color:#666666;font-size:12px;line-height:1.6;">Sent by Ominvo · <a href="https://ominvo.com" style="color:#888888;text-decoration:underline;">ominvo.com</a></p>
            </td>
          </tr>

          <!-- Unsubscribe -->
          <tr>
            <td>
              <div style="margin-top:32px;padding-top:20px;border-top:1px solid #222222;text-align:center;">
                <p style="margin:0;font-size:12px;color:#6b7280;">
                  You're receiving this because you enabled review alerts on your Ominvo account.<br/>
                  <a href="${unsubscribeUrl}" style="color:#9ca3af;text-decoration:underline;">Unsubscribe from review alerts</a>
                </p>
              </div>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>`

  const text = `New ${rating}-star review for ${businessName}

${reviewerName} (${stars})
${reviewText}

View and reply: ${dashboardUrl}

Reviews answered within 4 hours are 3x more likely to be updated by the customer.

—
Sent by Ominvo · ominvo.com`

  return { subject, html, text }
}
