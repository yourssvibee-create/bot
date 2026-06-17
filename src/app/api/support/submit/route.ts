import { Resend } from 'resend'

// NOTE: no Turnstile/rate-limit on this route — ND approved this risk for now, revisit before/after launch
const resend = new Resend(process.env.RESEND_API_KEY)

export async function POST(request: Request) {
  let body: unknown
  try {
    body = await request.json()
  } catch {
    return Response.json({ error: 'Invalid request body.' }, { status: 400 })
  }

  const { name, email, businessName, description, mediaLink } =
    body as Record<string, string | undefined>

  if (!name || typeof name !== 'string' || name.trim() === '') {
    return Response.json({ error: 'Name is required.' }, { status: 400 })
  }
  if (!email || typeof email !== 'string' || !email.includes('@')) {
    return Response.json({ error: 'A valid email address is required.' }, { status: 400 })
  }
  if (!businessName || typeof businessName !== 'string' || businessName.trim() === '') {
    return Response.json({ error: 'Business name is required.' }, { status: 400 })
  }
  if (!description || typeof description !== 'string' || description.trim() === '') {
    return Response.json({ error: 'Please describe your issue or question.' }, { status: 400 })
  }

  const mediaSection =
    mediaLink && typeof mediaLink === 'string' && mediaLink.trim() !== ''
      ? `<p style="margin:0 0 8px 0;"><strong>Media link:</strong> <a href="${mediaLink}">${mediaLink}</a></p>`
      : ''

  const html = `
    <div style="font-family:sans-serif;max-width:600px;margin:0 auto;color:#1a1a1a;">
      <h2 style="font-size:20px;margin:0 0 16px 0;">Support request from ${name}</h2>
      <p style="margin:0 0 8px 0;"><strong>Name:</strong> ${name}</p>
      <p style="margin:0 0 8px 0;"><strong>Email:</strong> ${email}</p>
      <p style="margin:0 0 8px 0;"><strong>Business:</strong> ${businessName}</p>
      <hr style="border:none;border-top:1px solid #e5e5e5;margin:16px 0;" />
      <p style="margin:0 0 8px 0;"><strong>Description:</strong></p>
      <p style="margin:0 0 16px 0;white-space:pre-wrap;">${description}</p>
      ${mediaSection}
    </div>
  `

  const { error } = await resend.emails.send({
    from: 'Ominvo <alerts@ominvo.com>',
    to: 'support@ominvo.com',
    replyTo: email,
    subject: `Support request from ${businessName}`,
    html,
  })

  if (error) {
    return Response.json({ error: error.message }, { status: 500 })
  }

  return Response.json({ success: true })
}
