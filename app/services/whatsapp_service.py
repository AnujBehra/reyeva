"""Business logic for AI WhatsApp Support Bot (Module 4 – outlined).

This module provides the architecture outline for the WhatsApp support bot.
Full implementation would integrate with WhatsApp Business API / Twilio,
classify intents, query order data, and manage escalations.
"""

import logging
from typing import Any

from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


# --- Intent classification ---

SUPPORTED_INTENTS = [
    "order_status",
    "return_policy",
    "refund_request",
    "product_inquiry",
    "general_query",
]

# Escalation rules
ESCALATION_KEYWORDS = ["refund", "complaint", "manager", "escalate", "urgent"]
REFUND_THRESHOLD_USD = 100.0


def classify_intent(message: str) -> str:
    """
    Classify user message intent.

    Full implementation would use AI for robust intent classification.
    This outline uses keyword matching as a placeholder.
    """
    message_lower = message.lower()
    if any(kw in message_lower for kw in ["order", "tracking", "delivery", "shipped"]):
        return "order_status"
    if any(kw in message_lower for kw in ["return", "exchange"]):
        return "return_policy"
    if any(kw in message_lower for kw in ["refund", "money back"]):
        return "refund_request"
    if any(kw in message_lower for kw in ["product", "price", "available"]):
        return "product_inquiry"
    return "general_query"


def should_escalate(message: str, intent: str) -> bool:
    """Determine if a message should be escalated to a human agent."""
    message_lower = message.lower()
    if intent == "refund_request":
        return True
    return any(kw in message_lower for kw in ESCALATION_KEYWORDS)


def handle_whatsapp_message(
    db: Session,
    session_id: str,
    message: str,
    user_phone: str | None = None,
) -> dict[str, Any]:
    """
    Architecture outline for handling a WhatsApp message.

    Full implementation would:
    1. Classify intent
    2. For order_status: query orders DB with order ID from message
    3. For return_policy: return policy text with AI personalization
    4. For refund_request: check amount, auto-escalate if > threshold
    5. For general: AI-powered response with product knowledge base
    6. Log conversation in ConversationLog table
    7. Return response with escalation flag

    Raises NotImplementedError for now.
    """
    raise NotImplementedError(
        "Module 4 is architecturally outlined. "
        "See README.md for full architecture and intent/escalation logic."
    )
