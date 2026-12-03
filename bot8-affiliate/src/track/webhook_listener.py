"""Webhook listener — tiny WSGI handler for two endpoints.

Deployed behind BOT8_WEBHOOK_BASE_URL. Can be run standalone with:

    poetry run python -m src.track.webhook_listener

or wired into any existing WSGI/ASGI host. Both hooks verify HMAC and
persist to Supabase; the attribution reconciler picks up the rows.

Endpoints:
  POST /hooks/signup    — fired by Ominvo on first paid signup
     body: {ominvo_customer_id, referral_code, tier, monthly_amount, signed_up_at}
     hmac: sha256(BOT8_OMINVO_API_KEY)

  POST /hooks/stripe    — fired by Stripe on invoice.payment_succeeded
     body: Stripe event
     hmac: Stripe-Signature (verified via BOT8_STRIPE_WEBHOOK_SECRET)
"""
from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any
from wsgiref.simple_server import make_server

from shared.config import get, is_placeholder
from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot8.track.webhook")


def _ominvo_secret() -> str:
    return get("BOT8_OMINVO_API_KEY", required=True)


def _stripe_secret() -> str:
    return get("BOT8_STRIPE_WEBHOOK_SECRET", required=True)


def _verify_hmac(body: bytes, header_sig: str, secret: str) -> bool:
    expected = hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header_sig or "")


def handle_signup(payload: dict[str, Any]) -> dict[str, Any]:
    code = payload.get("referral_code")
    if not code:
        return {"ok": False, "reason": "no_referral_code"}
    aff = fetch_one("SELECT id FROM bot8_affiliates WHERE tracking_code = %s", (code,))
    if not aff:
        log.warning("signup referred unknown code %s", code)
        return {"ok": False, "reason": "unknown_code"}
    existing = fetch_one(
        "SELECT id FROM bot8_conversions WHERE ominvo_customer_id = %s",
        (payload["ominvo_customer_id"],),
    )
    if existing:
        return {"ok": True, "reason": "already_logged"}
    execute(
        """
        INSERT INTO bot8_conversions
          (affiliate_id, ominvo_customer_id, tier, monthly_amount, converted_at, first_payment_at)
        VALUES (%s, %s, %s, %s, COALESCE(%s, NOW()), NOW())
        """,
        (
            aff["id"],
            payload["ominvo_customer_id"],
            payload.get("tier"),
            payload.get("monthly_amount"),
            payload.get("signed_up_at"),
        ),
    )
    # Mirror to prospect record for the dashboard.
    execute(
        """
        UPDATE bot8_affiliates
        SET last_active_at = NOW(), status = 'active'
        WHERE id = %s
        """,
        (aff["id"],),
    )
    return {"ok": True}


def handle_stripe_event(event: dict[str, Any]) -> dict[str, Any]:
    kind = event.get("type")
    obj = (event.get("data") or {}).get("object") or {}
    if kind == "invoice.payment_succeeded":
        customer = obj.get("customer")
        amount = (obj.get("amount_paid") or 0) / 100.0
        if not customer:
            return {"ok": False, "reason": "no_customer"}
        execute(
            """
            INSERT INTO bot8_payments(ominvo_customer_id, amount_usd, stripe_event_id, paid_at)
            VALUES (%s, %s, %s, NOW())
            ON CONFLICT (stripe_event_id) DO NOTHING
            """,
            (customer, amount, event.get("id")),
        )
        return {"ok": True}
    if kind == "customer.subscription.deleted":
        customer = obj.get("customer")
        execute(
            "UPDATE bot8_conversions SET is_still_subscribed = FALSE WHERE ominvo_customer_id = %s",
            (customer,),
        )
        return {"ok": True}
    return {"ok": True, "ignored": True}


# ─── Tiny WSGI glue ─────────────────────────────────────────────────────
def _app(environ, start_response):
    method = environ.get("REQUEST_METHOD")
    path = environ.get("PATH_INFO", "")
    try:
        size = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        size = 0
    body = environ["wsgi.input"].read(size) if size else b""

    if method != "POST":
        return _resp(start_response, 405, {"error": "method_not_allowed"})

    if path == "/hooks/signup":
        sig = environ.get("HTTP_X_OMINVO_SIGNATURE", "")
        if not _verify_hmac(body, sig, _ominvo_secret()):
            return _resp(start_response, 401, {"error": "bad_signature"})
        try:
            data = json.loads(body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return _resp(start_response, 400, {"error": "bad_json"})
        return _resp(start_response, 200, handle_signup(data))

    if path == "/hooks/stripe":
        sig = environ.get("HTTP_STRIPE_SIGNATURE", "")
        import stripe  # local import so unit tests don't need it
        stripe.api_key = get("BOT8_STRIPE_CONNECT_SECRET_KEY")
        try:
            event = stripe.Webhook.construct_event(body, sig, _stripe_secret())
        except Exception as e:  # noqa: BLE001
            log.warning("stripe webhook bad sig: %s", e)
            return _resp(start_response, 401, {"error": "bad_signature"})
        return _resp(start_response, 200, handle_stripe_event(event))

    return _resp(start_response, 404, {"error": "not_found"})


def _resp(start_response, code: int, body: dict[str, Any]):
    data = json.dumps(body).encode("utf-8")
    start_response(f"{code} OK", [("Content-Type", "application/json"), ("Content-Length", str(len(data)))])
    return [data]


def run(host: str = "0.0.0.0", port: int = 8008) -> None:
    log.info("bot8 webhook listener on %s:%d", host, port)
    with make_server(host, port, _app) as srv:
        srv.serve_forever()


if __name__ == "__main__":
    run()
