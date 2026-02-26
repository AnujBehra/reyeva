"""API routes for AI WhatsApp Support Bot (Module 4 – outlined)."""

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/api/v1", tags=["WhatsApp Bot (Outlined)"])


@router.post("/whatsapp/webhook")
def api_whatsapp_webhook():
    """
    WhatsApp webhook endpoint for incoming messages.

    **Module 4 – Architecture Outlined**

    This endpoint would:
    1. Receive incoming WhatsApp messages via Twilio / WhatsApp Business API
    2. Classify intent: order_status | return_policy | refund_request | general_query
    3. For order_status: query real orders database
    4. For return_policy: return policy text with AI personalization
    5. For refund_request: check amount, auto-escalate if > $100
    6. Log conversation in ConversationLog table
    7. Send response back via WhatsApp API

    Escalation rules:
    - Refund requests > $100
    - Repeated complaints (3+ in same session)
    - Explicit escalation keywords ("manager", "escalate", "urgent")

    See README.md for full architecture details.
    """
    raise HTTPException(
        status_code=501,
        detail={
            "message": "Module 4 (WhatsApp Bot) is architecturally outlined but not fully implemented.",
            "architecture": {
                "model": "ConversationLog (session_id, user_message, ai_response, detected_intent, escalated)",
                "intents": ["order_status", "return_policy", "refund_request", "product_inquiry", "general_query"],
                "escalation_rules": [
                    "refund_request intent auto-escalates",
                    "keywords: refund, complaint, manager, escalate, urgent",
                    "refund amount > $100",
                ],
                "integration": "Twilio / WhatsApp Business API webhook",
            },
        },
    )
