export function appealApprovedEmail(params: {
  businessName: string
  tierName: string
  decisionNote?: string
}): { subject: string; html: string; text: string } {
  const { businessName, tierName, decisionNote } = params
  const subject = 'Your appeal was approved'

  const noteBlock = decisionNote
    ? `<div style="background-color:rgba(255,255,255,0.04);border-radius:8px;padding:16px 20px;margin:0 0 24px 0;">
                <p style="margin:0 0 4px 0;color:#888888;font-size:12px;text-transform:uppercase;letter-spacing:0.5px;">Note from our team</p>
                <p style="margin:0;color:#cccccc;font-size:14px;line-height:1.6;">${decisionNote}</p>
              </div>`
    : ''

  const noteText = decisionNote ? `\nNote from our team:\n${decisionNote}\n` : ''

  const showGoodwill = tierName && tierName !== 'noob'
  const goodwillHtml = showGoodwill
    ? `<p style="margin:0 0 16px 0;color:#cccccc;font-size:14px;line-height:1.6;">As a goodwill gesture, your <strong style="color:#FFFFFF;">${tierName}</strong> tier has been reinstated. Head to <a href="https://ominvo.com/dashboard/settings" style="color:#F5B84B;text-decoration:none;">Settings → Subscription</a> to resubscribe and align your billing.</p>`
    : ''
  const goodwillText = showGoodwill
    ? `\nAs a goodwill gesture, your ${tierName} tier has been reinstated. Head to Settings → Subscription to resubscribe and align your billing.\n`
    : ''

  const html = `<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${subject}</title>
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

              <p style="margin:0 0 8px 0;color:#888888;font-size:12px;letter-spacing:1px;text-transform:uppercase;">Appeal decision · ${businessName}</p>

              <h1 style="margin:0 0 20px 0;color:#F5B84B;font-size:22px;font-weight:600;line-height:1.3;">Appeal approved</h1>

              <p style="margin:0 0 16px 0;color:#cccccc;font-size:14px;line-height:1.6;">Your suspension for <strong style="color:#FFFFFF;">${businessName}</strong> has been reversed. Your account access has been restored.</p>

              ${noteBlock}

              ${goodwillHtml}

              <a href="https://ominvo.com/login" style="display:inline-block;background-color:#F5B84B;color:#0A0A0A;text-decoration:none;font-size:14px;font-weight:600;padding:12px 24px;border-radius:999px;">Sign in</a>

            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="padding:32px 0 0 0;text-align:center;">
              <p style="margin:0;color:#666666;font-size:12px;line-height:1.6;">Sent by Ominvo · <a href="https://ominvo.com" style="color:#888888;text-decoration:underline;">ominvo.com</a></p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>`

  const text = `Appeal approved — ${businessName}

Your suspension for ${businessName} has been reversed. Your account access has been restored.
${noteText}${goodwillText}
—
Sent by Ominvo · ominvo.com`

  return { subject, html, text }
}
