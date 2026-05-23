import re

from app.models import Plan
from app.llm import LocalLLM


class Planner:
    def __init__(self):
        self.llm = LocalLLM()

    def extract_order_id(self, text):
        pattern = r"ORD[-]?\d+"
        match = re.search(pattern, text.upper())

        if match:
            return match.group(0)

        return None

    def create_plan(self, ticket):
        combined = f"{ticket.subject}\n{ticket.body}"
        order_id = self.extract_order_id(combined)

        text = combined.lower()

        if "refund" in text:
            return Plan(
                path="refund",
                needs_kb=True,
                needs_order_lookup=True,
                needs_human_approval=True,
                reason="Refund request detected",
                order_id=order_id
            )

        if "cancel" in text:
            return Plan(
                path="cancellation",
                needs_kb=True,
                needs_order_lookup=True,
                needs_human_approval=True,
                reason="Cancellation request detected",
                order_id=order_id
            )

        if "store credit" in text:
            return Plan(
                path="store_credit",
                needs_kb=True,
                needs_order_lookup=True,
                needs_human_approval=True,
                reason="Store credit request detected",
                order_id=order_id
            )

        if "where is my order" in text or "tracking" in text or "shipment" in text:
            return Plan(
                path="shipping",
                needs_kb=False,
                needs_order_lookup=True,
                needs_human_approval=False,
                reason="Shipping query detected",
                order_id=order_id
            )

        if "return" in text:
            return Plan(
                path="return",
                needs_kb=True,
                needs_order_lookup=True,
                needs_human_approval=False,
                reason="Return request detected",
                order_id=order_id
            )

        if "warranty" in text or "faulty" in text or "broken" in text or "damaged" in text:
            return Plan(
                path="product_issue",
                needs_kb=True,
                needs_order_lookup=order_id is not None,
                needs_human_approval=False,
                reason="Product issue detected",
                order_id=order_id
            )

        if "account" in text or "login" in text or "password" in text:
            return Plan(
                path="account_issue",
                needs_kb=True,
                needs_order_lookup=False,
                needs_human_approval=False,
                reason="Account issue detected",
                order_id=order_id
            )

        prompt = f"""
You are a support ticket planner.

Return JSON only.

Valid paths:
refund
shipping
return
cancellation
account_issue
product_issue
unknown

Rules:
- refunds require human approval
- cancellations require human approval
- store credit requires human approval
- unknown should escalate

Ticket:
{combined}

Format:
{{
    "path": "",
    "needs_kb": true,
    "needs_order_lookup": false,
    "needs_human_approval": false,
    "reason": ""
}}
"""

        result = self.llm.generate_json(prompt)

        if not result:
            return Plan(
                path="unknown",
                needs_kb=False,
                needs_order_lookup=False,
                needs_human_approval=False,
                reason="Planner fallback failed",
                order_id=order_id
            )

        return Plan(
            path=result.get("path", "unknown"),
            needs_kb=result.get("needs_kb", False),
            needs_order_lookup=result.get("needs_order_lookup", False),
            needs_human_approval=result.get("needs_human_approval", False),
            reason=result.get("reason", ""),
            order_id=order_id
        )