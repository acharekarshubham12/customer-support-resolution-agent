import time
import requests

from app.retriever import KnowledgeRetriever
from app.models import OrderResult


class AgentTools:
    def __init__(self):
        self.retriever = KnowledgeRetriever()
        self.api_base = "http://localhost:8080"

    def search_knowledge_base(self, query):
        return self.retriever.search(query)

    def get_order_status(self, order_id, retries=2):
        for attempt in range(retries + 1):
            try:
                response = requests.get(
                    f"{self.api_base}/orders/{order_id}",
                    timeout=3
                )

                if response.status_code == 200:
                    return OrderResult(
                        found=True,
                        data=response.json()
                    )

                if response.status_code == 404:
                    return OrderResult(
                        found=False,
                        error="Order not found"
                    )

                if response.status_code >= 500:
                    if attempt < retries:
                        time.sleep(1)
                        continue

                    return OrderResult(
                        found=False,
                        error="Order API server error"
                    )

            except requests.Timeout:
                if attempt < retries:
                    time.sleep(1)
                    continue

                return OrderResult(
                    found=False,
                    error="Order API timeout"
                )

            except Exception as e:
                return OrderResult(
                    found=False,
                    error=str(e)
                )

        return OrderResult(
            found=False,
            error="Unknown API failure"
        )

    def escalate_ticket(self, ticket_id, reason):
        return {
            "ticket_id": ticket_id,
            "status": "escalated",
            "reason": reason
        }

    def request_human_approval(self, action, details):
        return {
            "approval_required": True,
            "action": action,
            "details": details
        }