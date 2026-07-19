export function waitlistLaunchEmail(params: { name?: string; position: number; referralCode: string }): { subject: string; html: string } {
  const { name, position, referralCode } = params
  const subject = "You're on the Ominvo launch list"
  const greeting = name ? `<p style="margin:0 0 16px 0;color:#cccccc;font-size:15px;line-height:1.6;">Hi ${name},</p>` : ''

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

          <!-- Divider -->
          <tr>
            <td style="padding:0 0 32px 0;">
              <div style="height:1px;background:linear-gradient(90deg,#F5B84B,rgba(245,184,75,0.1));"></div>
            </td>
          </tr>

          <!-- Card -->
          <tr>
            <td style="background-color:#141414;border:1px solid rgba(255,255,255,0.08);border-radius:16px;padding:32px;">

              <h1 style="margin:0 0 24px 0;color:#FFFFFF;font-family:Georgia,serif;font-size:26px;font-weight:400;letter-spacing:-0.5px;">You're #${position} on the launch list.</h1>

              ${greeting}

              <p style="margin:0 0 16px 0;color:#cccccc;font-size:15px;line-height:1.6;">You're first in line for public launch. We'll email you before we open to everyone, with early access and beta pricing locked in.</p>

              <p style="margin:0;color:#cccccc;font-size:15px;line-height:1.6;">Follow our build at <a href="https://ominvo.com" style="color:#F5B84B;text-decoration:none;">ominvo.com</a>.</p>

            </td>
          </tr>

          <!-- Referral -->
          <tr>
            <td style="padding:32px 0 0 0;">
              <div style="background-color:#141414;border:1px solid rgba(245,184,75,0.2);border-radius:16px;padding:32px;">
                <h2 style="margin:0 0 16px 0;color:#F5B84B;font-family:Georgia,serif;font-size:18px;font-weight:400;letter-spacing:-0.3px;">Share this with someone building the same thing.</h2>
                <p style="margin:0 0 20px 0;color:#cccccc;font-size:14px;line-height:1.6;">If they join through your link, I'll credit you one free month when we launch. No cap. This is how solo founders grow — one honest recommendation at a time.</p>
                <div style="background-color:#0A0A0A;border:1px solid rgba(255,255,255,0.08);border-radius:8px;padding:16px;text-align:center;">
                  <p style="margin:0 0 4px 0;color:#666666;font-size:11px;letter-spacing:1px;text-transform:uppercase;">Your link</p>
                  <p style="margin:0;color:#F5B84B;font-family:'SF Mono','Monaco','Menlo',monospace;font-size:15px;word-break:break-all;">https://ominvo.com/waitlist?ref=${referralCode}</p>
                </div>
              </div>
            </td>
          </tr>

          <!-- Divider -->
          <tr>
            <td style="padding:32px 0;">
              <div style="height:1px;background:linear-gradient(90deg,rgba(245,184,75,0.1),#F5B84B,rgba(245,184,75,0.1));"></div>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="text-align:center;">
              <p style="margin:0 0 8px 0;color:#666666;font-size:13px;line-height:1.6;">— The Ominvo Team</p>
              <p style="margin:0 0 8px 0;"><a href="mailto:support@ominvo.com" style="color:#888888;text-decoration:underline;font-size:12px;">support@ominvo.com</a></p>
              <p style="margin:0;color:#444444;font-size:11px;line-height:1.6;">© 2026 YoursVibe LLC. Ominvo is a DBA of YoursVibe LLC.</p>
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
