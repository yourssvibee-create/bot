export interface MonthlyReportStats {
  reviews: number | null
  avgStar: number | null
  aiReplies: number
  responseRate: number | null
}

export function buildMonthlyReportEmail(args: {
  businessName: string
  monthLabel: string
  stats: MonthlyReportStats
}): { subject: string; html: string } {
  const { businessName, monthLabel, stats } = args

  const subject = `Your ${monthLabel} review snapshot — ${businessName}`

  function esc(s: string): string {
    return s
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
  }

  function fmtReviews(n: number | null): string | null {
    return n === null ? null : String(n)
  }

  function fmtAvgStar(n: number | null): string | null {
    return n === null ? null : `${n.toFixed(1)} &#9733;`
  }

  function fmtAiReplies(n: number): string {
    return String(n)
  }

  function fmtResponseRate(n: number | null): string | null {
    return n === null ? null : `${n}%`
  }

  function statCard(label: string, value: string | null): string {
    const isNull = value === null
    const display = isNull ? '&mdash;' : esc(value)
    const valueColor = isNull ? '#cccccc' : '#111111'
    const noDataRow = isNull
      ? `<p style="margin:4px 0 0 0;font-size:11px;color:#bbbbbb;font-family:'Helvetica Neue',Arial,sans-serif;">No data yet</p>`
      : ''
    return `<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color:#f7f7f7;border-radius:10px;"><tr><td style="padding:18px 16px;"><p style="margin:0 0 10px 0;font-size:10px;color:#888888;text-transform:uppercase;letter-spacing:1px;font-family:'Helvetica Neue',Arial,sans-serif;">${esc(label)}</p><p style="margin:0;font-size:28px;font-weight:700;color:${valueColor};font-family:Georgia,serif;line-height:1;">${display}</p>${noDataRow}</td></tr></table>`
  }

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

          <!-- HEADER: dark bar with OMINVO wordmark + Monthly Report label -->
          <tr>
            <td style="background-color:#0a0a0a;padding:20px 32px;border-radius:12px 12px 0 0;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>
                  <td>
                    <span style="font-family:Georgia,serif;font-size:20px;color:#ffffff;letter-spacing:2px;font-weight:normal;">OMINVO</span><span style="display:inline-block;width:5px;height:5px;background-color:#F5B84B;border-radius:50%;margin-left:3px;vertical-align:top;margin-top:6px;"></span>
                  </td>
                  <td align="right">
                    <span style="font-size:11px;color:#F5B84B;letter-spacing:1.5px;text-transform:uppercase;font-weight:600;font-family:'Helvetica Neue',Arial,sans-serif;">Monthly Report</span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- BODY -->
          <tr>
            <td style="padding:32px;">

              <!-- Greeting -->
              <p style="margin:0 0 28px 0;font-size:16px;color:#111111;line-height:1.6;font-family:'Helvetica Neue',Arial,sans-serif;">
                Hi <strong>${esc(businessName)}</strong>, here&rsquo;s your <strong>${esc(monthLabel)}</strong> review snapshot.
              </p>

              <!-- 2x2 stat grid -->
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>
                  <td width="50%" valign="top" style="padding:0 8px 12px 0;">
                    ${statCard('Reviews received', fmtReviews(stats.reviews))}
                  </td>
                  <td width="50%" valign="top" style="padding:0 0 12px 8px;">
                    ${statCard('Average star rating', fmtAvgStar(stats.avgStar))}
                  </td>
                </tr>
                <tr>
                  <td width="50%" valign="top" style="padding:0 8px 0 0;">
                    ${statCard('AI replies sent', fmtAiReplies(stats.aiReplies))}
                  </td>
                  <td width="50%" valign="top" style="padding:0 0 0 8px;">
                    ${statCard('Response rate', fmtResponseRate(stats.responseRate))}
                  </td>
                </tr>
              </table>

              <!-- CTA button -->
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="margin-top:32px;">
                <tr>
                  <td align="center">
                    <a href="https://ominvo.com/dashboard" style="display:inline-block;background-color:#F5B84B;color:#111111;font-size:14px;font-weight:700;text-decoration:none;padding:12px 24px;border-radius:100px;font-family:'Helvetica Neue',Arial,sans-serif;">View your dashboard</a>
                  </td>
                </tr>
              </table>

            </td>
          </tr>

          <!-- FOOTER -->
          <tr>
            <td style="padding:16px 32px 28px;border-top:1px solid #eeeeee;border-radius:0 0 12px 12px;">
              <p style="margin:0;font-size:11px;color:#aaaaaa;line-height:1.7;font-family:'Helvetica Neue',Arial,sans-serif;">
                You&rsquo;re receiving this because you&rsquo;re on Ominvo GigaChad. Manage email preferences in Settings.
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
