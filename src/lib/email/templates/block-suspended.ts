export function blockSuspendedEmail(params: {
  businessName: string
  reasonText: string
  appealUrl: string
}): { subject: string; html: string; text: string } {
  const { businessName, reasonText, appealUrl } = params
  const subject = 'Your Ominvo account has been suspended'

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

              <p style="margin:0 0 8px 0;color:#888888;font-size:12px;letter-spacing:1px;text-transform:uppercase;">Account notice · ${businessName}</p>

              <h1 style="margin:0 0 20px 0;color:#FFFFFF;font-size:22px;font-weight:600;line-height:1.3;">Account suspended</h1>

              <p style="margin:0 0 16px 0;color:#cccccc;font-size:14px;line-height:1.6;">Your Ominvo account for <strong style="color:#FFFFFF;">${businessName}</strong> has been suspended. Here's why:</p>

              <div style="background-color:rgba(255,255,255,0.04);border-left:3px solid #F5B84B;border-radius:0 8px 8px 0;padding:16px 20px;margin:0 0 24px 0;">
                <p style="margin:0;color:#cccccc;font-size:14px;line-height:1.6;">${reasonText}</p>
              </div>

              <p style="margin:0 0 24px 0;color:#cccccc;font-size:14px;line-height:1.6;">You have 30 days from today to submit an appeal. If you don't appeal within that window, this decision becomes final.</p>

              <a href="${appealUrl}" style="display:inline-block;background-color:#FFFFFF;color:#0A0A0A;text-decoration:none;font-size:14px;font-weight:600;padding:12px 24px;border-radius:999px;">Submit an appeal</a>

              <p style="margin:24px 0 0 0;color:#666666;font-size:12px;line-height:1.6;">Questions? Reply to this email or contact <a href="mailto:support@ominvo.com" style="color:#888888;text-decoration:underline;">support@ominvo.com</a>.</p>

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

  const text = `Account suspended — ${businessName}

Your Ominvo account for ${businessName} has been suspended.

Reason:
${reasonText}

You have 30 days from today to submit an appeal. If you don't appeal within that window, this decision becomes final.

Submit an appeal: ${appealUrl}

Questions? Contact support@ominvo.com.

—
Sent by Ominvo · ominvo.com`

  return { subject, html, text }
}
