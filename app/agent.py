import json

from app.tools import AgentTools
from app.planner import Planner
from app.llm import LocalLLM
from app.models import AgentResponse


class SupportAgent:
    def __init__(self):
        self.tools = AgentTools()
        self.planner = Planner()
        self.llm = LocalLLM()

    def resolve_ticket(self, ticket):
        tool_calls = []

        plan = self.planner.create_plan(ticket)

        if plan.path == "unknown":
            return AgentResponse(
                ticket_id=ticket.ticket_id,
                status="escalated",
                response="Unable to determine intent confidently. Escalated to human support.",
                tool_calls=["planner"]
            )

        kb_context = ""
        order_context = ""

        if plan.needs_kb:
            kb_results = self.tools.search_knowledge_base(
                f"{ticket.subject} {ticket.body}"
            )

            tool_calls.append("knowledge_base_search")

            kb_context = "\n\n".join(
                [
                    f"{item.source}: {item.content}"
                    for item in kb_results
                ]
            )

        if plan.needs_order_lookup:
            if not plan.order_id:
                return AgentResponse(
                    ticket_id=ticket.ticket_id,
                    status="escalated",
                    response="Order lookup required but no valid order ID was found.",
                    tool_calls=tool_calls + ["planner"]
                )

            order_result = self.tools.get_order_status(plan.order_id)

            tool_calls.append("order_lookup")

            if not order_result.found:
                return AgentResponse(
                    ticket_id=ticket.ticket_id,
                    status="escalated",
                    response=f"Order lookup failed: {order_result.error}",
                    tool_calls=tool_calls
                )

            order_context = json.dumps(order_result.data, indent=2)

        if plan.needs_human_approval:
            tool_calls.append("human_approval")

            return AgentResponse(
                ticket_id=ticket.ticket_id,
                status="awaiting_approval",
                response=f"{plan.path.replace('_', ' ').title()} request requires human approval before execution.",
                tool_calls=tool_calls,
                approval_required=True,
                approval_draft=f"Approval required for {plan.path}"
            )

        prompt = f"""
You are a customer support resolution agent.

Rules:
- Keep responses concise.
- Maximum 4 short sentences.
- Use only provided order data and knowledge base context.
- Do not invent policies or promises.
- Do not use greetings.
- Do not use sign-offs.
- Sound like an internal support automation system.
- Be factual and direct.

Customer ticket:
Subject: {ticket.subject}
Body: {ticket.body}

Knowledge base:
{kb_context}

Order data:
{order_context}

Response:
"""

        response = self.llm.generate(prompt)

        if not response or response.startswith("ERROR:"):
            return AgentResponse(
                ticket_id=ticket.ticket_id,
                status="escalated",
                response="LLM generation failed.",
                tool_calls=tool_calls
            )

        cleaned = response.strip()

        return AgentResponse(
            ticket_id=ticket.ticket_id,
            status="resolved",
            response=cleaned,
            tool_calls=tool_calls
        )