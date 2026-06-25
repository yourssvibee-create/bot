import { NextResponse } from "next/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

// Shallow health check — only verifies the Next.js app itself is alive.
// No DB, no Stripe, no Anthropic. Used by auto-rollback workflow.
// For full service health (Supabase + Stripe + Anthropic), use /api/health.
export async function GET() {
  return NextResponse.json(
    { status: "ok", timestamp: new Date().toISOString() },
    { status: 200 }
  );
}
