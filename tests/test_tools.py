from __future__ import annotations

from support_agent.tools import (
    check_account_status,
    create_support_ticket,
    lookup_order,
)


def test_lookup_order_known():
    result = lookup_order.invoke({"order_id": "ORD-1001"})
    assert result["found"] is True
    assert result["status"] == "shipped"
    assert "estimated_delivery" in result


def test_lookup_order_unknown():
    result = lookup_order.invoke({"order_id": "ORD-9999"})
    assert result["found"] is False
    assert "error" in result


def test_check_account_status():
    result = check_account_status.invoke({"customer_id": "CUST-002"})
    assert result["found"] is True
    assert result["billing_issue"] is True


def test_create_support_ticket_normalises_priority():
    result = create_support_ticket.invoke(
        {"subject": "x", "description": "y", "priority": "BOGUS"}
    )
    assert result["priority"] == "normal"
    assert result["ticket_id"].startswith("TKT-")
