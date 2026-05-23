def build_resolution_prompt(ticket, plan, kb_context="", order_context=""):
    return f"""
You are a customer support resolution assistant.

Rules:
- Use only the provided information.
- Do not invent policies.
- If information is insufficient, say escalation is needed.
- Be clear and professional.

Ticket:
Subject: {ticket.subject}
Message: {ticket.body}

Planned path:
{plan.path}

Knowledge Base Context:
{kb_context}

Order Context:
{order_context}

Return JSON only:

{{
    "response": "",
    "status": "resolved",
    "confidence": 0.0
}}
"""