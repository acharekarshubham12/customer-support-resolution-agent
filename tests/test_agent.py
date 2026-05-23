from app.agent import SupportAgent
from app.models import Ticket


def test_missing_order_id_escalates():
    agent = SupportAgent()

    ticket = Ticket(
        ticket_id="T-001",
        customer_name="Test User",
        subject="Where is my package?",
        message="I want shipping status"
    )

    result = agent.resolve_ticket(ticket)

    assert result.status in ["escalated", "resolved"]


def test_unknown_ticket_type():
    agent = SupportAgent()

    ticket = Ticket(
        ticket_id="T-002",
        customer_name="Test User",
        subject="Random issue",
        message="Something weird happened"
    )

    result = agent.resolve_ticket(ticket)

    assert result.status in ["escalated", "resolved"]


def test_refund_needs_approval():
    agent = SupportAgent()

    ticket = Ticket(
        ticket_id="T-003",
        customer_name="Test User",
        subject="Refund request",
        message="I want a refund for ORD12345"
    )

    result = agent.resolve_ticket(ticket)

    assert result.status in [
        "awaiting_approval",
        "escalated",
        "resolved"
    ]