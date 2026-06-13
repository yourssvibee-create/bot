export function inviteEmail(params: {
  businessName: string
  inviterEmail: string
  acceptUrl: string
  expiresAt: Date
}): { subject: string; html: string; text: string } {
  const { businessName, inviterEmail, acceptUrl, expiresAt } = params

  const subject = `You've been invited to join ${businessName} on Ominvo`

  const dateStr = expiresAt.toLocaleDateString('en-US', {
    weekday: 'long',
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
  const timeStr = expiresAt.toLocaleTimeString('en-US', {
    hour: 'numeric',
    minute: '2-digit',
    hour12: true,
  })
  const formattedExpiry = `${dateStr} at ${timeStr}`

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
              <a href="https://ominvo.com" style="text-decoration:none;">
                <span style="font-family:Georgia,serif;font-size:28px;color:#FFFFFF;letter-spacing:-1px;">ominvo</span><span style="display:inline-block;width:8px;height:8px;background:#F5B84B;border-radius:50%;margin-left:4px;vertical-align:top;margin-top:4px;"></span>
              </a>
            </td>
          </tr>

          <!-- Card -->
          <tr>
            <td style="background-color:#141414;border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:32px;">

              <p style="margin:0 0 20px 0;color:#888888;font-size:12px;letter-spacing:1px;text-transform:uppercase;">Team invite &middot; ${businessName}</p>

              <p style="margin:0 0 16px 0;color:#FFFFFF;font-size:20px;font-family:Georgia,serif;line-height:1.4;">Hello,</p>

              <p style="margin:0 0 28px 0;color:#cccccc;font-size:15px;line-height:1.6;">
                <strong style="color:#FFFFFF;">${inviterEmail}</strong> has invited you to join <strong style="color:#FFFFFF;">${businessName}</strong> on Ominvo &mdash; the AI-powered Google review management platform.
              </p>

              <a href="${acceptUrl}" style="display:inline-block;background-color:#F5B84B;color:#000000;text-decoration:none;font-size:14px;font-weight:700;padding:14px 28px;border-radius:999px;margin-bottom:28px;">Accept invitation &rarr;</a>

              <p style="margin:28px 0 12px 0;color:#888888;font-size:13px;line-height:1.6;">
                This invitation expires on <span style="color:#cccccc;">${formattedExpiry}</span>.
              </p>

              <p style="margin:0;color:#666666;font-size:12px;line-height:1.6;font-style:italic;">
                If you weren&apos;t expecting this invitation, you can safely ignore this email.
              </p>

            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="padding:32px 0 0 0;text-align:center;">
              <p style="margin:0;color:#666666;font-size:12px;line-height:1.6;">
                Sent by the Ominvo team &middot; <a href="https://ominvo.com" style="color:#888888;text-decoration:underline;">ominvo.com</a>
              </p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>`

  const text = `${subject}

Hello,

${inviterEmail} has invited you to join ${businessName} on Ominvo — the AI-powered Google review management platform.

Accept your invitation:
${acceptUrl}

This invitation expires on ${formattedExpiry}.

If you weren't expecting this invitation, you can safely ignore this email.

—
Sent by the Ominvo team · ominvo.com`

  return { subject, html, text }
}
