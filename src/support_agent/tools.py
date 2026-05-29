from __future__ import annotations

import random
import uuid
from datetime import datetime, timedelta, timezone

from langchain_core.tools import tool

_MOCK_ORDERS = {
    "ORD-1001": {"status": "shipped", "carrier": "UPS", "eta_days": 2, "total": 89.99},
    "ORD-1002": {"status": "processing", "carrier": None, "eta_days": 5, "total": 245.50},
    "ORD-1003": {"status": "delivered", "carrier": "FedEx", "eta_days": 0, "total": 19.99},
    "ORD-1004": {"status": "cancelled", "carrier": None, "eta_days": None, "total": 0.0},
}

_MOCK_ACCOUNTS = {
    "CUST-001": {"name": "Alex Kim", "plan": "Pro", "active": True, "billing_issue": False},
    "CUST-002": {"name": "Priya Singh", "plan": "Free", "active": True, "billing_issue": True},
    "CUST-003": {"name": "Sam Patel", "plan": "Enterprise", "active": False, "billing_issue": False},
}


@tool
def lookup_order(order_id: str) -> dict:
    """Look up the status, carrier, and ETA of an order by its order ID (e.g. ORD-1001)."""
    order = _MOCK_ORDERS.get(order_id.upper().strip())
    if not order:
        return {"error": f"Order {order_id} not found", "found": False}
    result = {"order_id": order_id.upper().strip(), "found": True, **order}
    if order["eta_days"] is not None and order["status"] not in ("delivered", "cancelled"):
        eta = datetime.now(timezone.utc) + timedelta(days=order["eta_days"])
        result["estimated_delivery"] = eta.strftime("%Y-%m-%d")
    return result


@tool
def check_account_status(customer_id: str) -> dict:
    """Look up a customer's account: plan, active status, and outstanding billing issues."""
    account = _MOCK_ACCOUNTS.get(customer_id.upper().strip())
    if not account:
        return {"error": f"Customer {customer_id} not found", "found": False}
    return {"customer_id": customer_id.upper().strip(), "found": True, **account}


@tool
def create_support_ticket(subject: str, description: str, priority: str = "normal") -> dict:
    """Open a support ticket for human follow-up.

    Args:
        subject: Short ticket title.
        description: Detailed description of the issue.
        priority: One of 'low', 'normal', 'high', 'urgent'.
    """
    priority = priority.lower().strip()
    if priority not in {"low", "normal", "high", "urgent"}:
        priority = "normal"
    ticket_id = f"TKT-{uuid.uuid4().hex[:8].upper()}"
    return {
        "ticket_id": ticket_id,
        "subject": subject,
        "priority": priority,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "queue_eta_minutes": random.randint(5, 45),
    }


ALL_TOOLS = [lookup_order, check_account_status, create_support_ticket]
