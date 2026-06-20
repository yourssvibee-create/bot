export function appealDeniedEmail(params: {
  businessName: string
  decisionNote?: string
}): { subject: string; html: string; text: string } {
  const { businessName, decisionNote } = params
  const subject = 'Your appeal was denied'

  const noteBlock = decisionNote
    ? `<div style="background-color:rgba(255,255,255,0.04);border-radius:8px;padding:16px 20px;margin:0 0 24px 0;">
                <p style="margin:0 0 4px 0;color:#888888;font-size:12px;text-transform:uppercase;letter-spacing:0.5px;">Reason</p>
                <p style="margin:0;color:#cccccc;font-size:14px;line-height:1.6;">${decisionNote}</p>
              </div>`
    : ''

  const noteText = decisionNote ? `\nReason:\n${decisionNote}\n` : ''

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

              <h1 style="margin:0 0 20px 0;color:#FFFFFF;font-size:22px;font-weight:600;line-height:1.3;">Appeal denied</h1>

              <p style="margin:0 0 16px 0;color:#cccccc;font-size:14px;line-height:1.6;">After reviewing your appeal for <strong style="color:#FFFFFF;">${businessName}</strong>, we're standing by the original suspension.</p>

              ${noteBlock}

              <p style="margin:0;color:#888888;font-size:13px;line-height:1.6;">This decision is final. The account remains suspended and no refund applies.</p>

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

  const text = `Appeal denied — ${businessName}

After reviewing your appeal for ${businessName}, we're standing by the original suspension.
${noteText}
This decision is final. The account remains suspended and no refund applies.

—
Sent by Ominvo · ominvo.com`

  return { subject, html, text }
}
